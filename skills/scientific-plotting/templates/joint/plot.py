"""Two projections of the same rows. Coordinates in millimetres, upper left origin."""

from math import ceil, cos, floor, sin, tau

from canvas import INK, MID, RULE, require
from keys import blade
from pairs import group

SHAPES = ("circle", "diamond", "square")
NEUTRAL = "#898989"
HIST = "#8593a0"


def clip(vertices, edge, sign):
    result = []
    for (a, b), (c, d) in zip(vertices[-1:] + vertices[:-1], vertices):
        before = sign * (a - edge) >= 0
        after = sign * (c - edge) >= 0
        if before != after:
            result.append((edge, b + (d - b) * (edge - a) / (c - a)))
        if after:
            result.append((c, d))
    return result


def point(p, x, y, r, groups, inks, active, muted, tag):
    # A piece encodes presence of a group, not its share of all rows at this position.
    shapes = (
        [(cos(i * tau / 28), sin(i * tau / 28)) for i in range(28)],
        [(-1, 0), (0, -1), (1, 0), (0, 1)],
        [(-0.88, -0.88), (0.88, -0.88), (0.88, 0.88), (-0.88, 0.88)],
    )
    for i, name in enumerate(groups):
        k, c = inks[name]
        poly = shapes[k]
        if i:
            poly = clip(poly, 2 * i / len(groups) - 1, 1)
        if i + 1 < len(groups):
            poly = clip(poly, 2 * (i + 1) / len(groups) - 1, -1)
        p.poly(
            [(x + dx * r, y + dy * r) for dx, dy in poly],
            NEUTRAL if muted and name not in active else c,
            "none",
            gid=f"{tag}-{k}",
        )


def ruler(rows, i, spec, start, end):
    vals = [r.values[i] for r in rows]
    lo, hi = min(vals) - 2 * spec.step, max(vals) + 2 * spec.step
    width = abs(end - start) / float((hi - lo) / spec.step)
    require(
        width >= 0.8,
        f"{spec.label} is too dense. Enlarge, split or use a calibrated density view.",
    )

    def place(v):
        return start + float((v - lo) / (hi - lo)) * (end - start)

    ticks = [spec.tick * k for k in range(ceil(lo / spec.tick), floor(hi / spec.tick) + 1)]
    if len(ticks) < 2:
        ticks = [lo, hi]
    require(len(ticks) <= 12, f"Increase tick spacing for {spec.label}.")
    return place, width, ticks


def tick(v):
    return format(v.normalize(), "f") if v else "0"


def chart(p, origin, view, axes, rows, pick, inks, meta, muted, example):
    ox, oy = origin
    i = 2 * view
    sx, sy = axes[i : i + 2]
    left, right, top, bottom = ox + 16, ox + 75, oy + 16, oy + 54
    X, dx, xt = ruler(rows, i, sx, left, right)
    Y, dy, yt = ruler(rows, i + 1, sy, bottom, top)
    sites = group(rows, (i, i + 1))
    p.heading(ox + 2, oy + 2.6, meta["panels"][view], ox + 58)
    p.text(ox + 86, oy + 2.6, f"{len(sites)} positions", align="right", size=7, c=MID)
    p.rule(left, top, left, bottom, INK, 0.55, gid=f"y-axis-{view}")
    p.rule(left, bottom, right, bottom, INK, 0.55, gid=f"x-axis-{view}")
    for j, v in enumerate(xt):
        p.rule(X(v), bottom, X(v), bottom + 1, INK, 0.5, gid=f"tick-{i}-{j}")
        p.text(X(v), bottom + 3.2, tick(v), 7, gid=f"number-{i}-{j}")
    for j, v in enumerate(yt):
        p.rule(left - 1, Y(v), left, Y(v), INK, 0.5, gid=f"tick-{i + 1}-{j}")
        p.text(left - 1.5, Y(v), tick(v), 7, "right", span=7, gid=f"number-{i + 1}-{j}")
    u = left + 29.5
    v = (top + bottom) / 2
    for vertical, ax in enumerate((sx, sy)):
        title = f"{ax.label} ({ax.unit})"
        w = p.s.extent(title, p.s.body)
        space = 14 if example else 0
        require(w + space <= (42 if vertical else 62), f"Shorten {ax.label}.")
        x, y = (ox + 3.7, v - space / 2) if vertical else (u + space / 2, bottom + 8)
        p.text(x, y, title, rotation=90 * vertical, gid=f"label-{i + vertical}")
        if example:
            blade(
                p,
                x if vertical else x - w / 2 - 12,
                y + w / 2 + 12 if vertical else y,
                10,
                "sepal" if vertical else "petal",
                vertical=vertical,
                dimension="width" if view else "length",
            )
    # The same absolute count uses the same physical length on all four sides.
    cap = meta["count_limit"]
    unit = 8.4 / cap
    p.line([(left - 1, top - 1), (left - 1, top - 9.4), (left - 2, top - 9.4)], MID, 0.45)
    p.text(left - 2.8, top - 9.4, str(cap), 7, "right")
    p.text(left - 2.8, top - 5.8, "n", 7, "right", italic=True)
    # Leave room for a measurement tick exactly at the edge of a small domain.
    top_gap = 3.1 if Y(yt[-1]) - top < 0.8 else 2.2
    p.text(left - 2.8, top - top_gap, "0", 7, "right")
    p.line(
        [(right + 1, bottom + 1), (right + 9.4, bottom + 1), (right + 9.4, bottom + 2)],
        MID,
        0.45,
    )
    tick_edge = X(xt[-1]) + p.s.extent(tick(xt[-1]), 7) / 2
    zero_edge = right + 2 - p.s.extent("0", 7) / 2
    count_y = bottom + (6.6 if tick_edge + 0.7 > zero_edge else 4)
    for a, t in [(2, "0"), (5.7, "n"), (10.3, str(cap))]:
        p.text(right + a, count_y, t, 7, italic=t == "n")
    p.rule(left, top - 1, right, top - 1, RULE, 0.45)
    p.rule(right + 1, top, right + 1, bottom, RULE, 0.45)
    for dim, pos, step in [(i, X, dx), (i + 1, Y, dy)]:
        for j, ((val,), members) in enumerate(group(rows, [dim]).items()):
            active = any(r.key in pick for r in members)
            c = INK if active else HIST
            a = pos(val)
            b = len(members) * unit
            w = min(0.79 * step, 2.5)
            tag = f"bar-{dim}-{j}"
            if active:
                ends = ((a, top), (a, bottom)) if dim == i else ((left, a), (right, a))
                p.line(ends, "#657689", 0.42, dash=True, gid="guide-" + tag)
            if dim == i:
                box = (a - w / 2, top - 1 - b, w, b)
            else:
                box = (right + 1, a - w / 2, b, w)
            p.box(*box, c, gid=tag)
            meta["bars"][tag] = {"axis": dim, "value": str(val), "ids": [m.key for m in members]}
    for j, ((a, b), members) in enumerate(sites.items()):
        x, y = X(a), Y(b)
        tag = f"site-{view}-{j}"
        names = [k for k in inks if any(r.group == k for r in members)]
        active = [r.group for r in members if r.key in pick]
        radius = min(0.56, min(dx, dy) * 0.39)
        point(p, x, y, radius, names, inks, active, muted, tag)
        if active:
            diameter = min(dx, dy) * 1.26
            p.oval(
                x,
                y,
                min(2.55, diameter),
                min(2.55, diameter),
                "none",
                INK,
                0.52,
                gid="ring-" + tag,
            )
        meta["sites"][tag] = {
            "view": view,
            "values": [str(a), str(b)],
            "center": [x, y],
            "pieces": [f"{tag}-{inks[k][0]}" for k in names],
            "ids": [m.key for m in members],
        }
    meta["rectangles"].append([left, top, right, bottom])


def table(p, x, y, axes, chosen, labels, inks, example):
    p.heading(
        x + 2,
        y + 3.3,
        "Selected records (cm)" if example else "Selected records",
        x + 58,
    )
    n = len(chosen)
    p.text(
        x + 86,
        y + 3.3,
        f"First 3 of {n}" if n > 3 else f"{n} record" + ("s" if n != 1 else ""),
        7,
        "right",
        c=MID,
    )
    cols = [x + 6, x + 14.5, x + 38, x + 51, x + 64, x + 78]
    for u, label in zip(cols[:2], ("ID", "Group")):
        p.text(
            u,
            y + 12,
            label,
            7,
            bold=True,
            align="left" if label == "Group" else "center",
        )
    for j, a in enumerate(axes):
        u = cols[2 + j]
        name = ("Petal" if j % 2 == 0 else "Sepal") if example else a.label
        p.text(u, y + 8.7, name, 7, bold=True, span=13.8)
        p.text(
            u,
            y + 12.1,
            ("length" if j < 2 else "width") if example else a.unit,
            7,
            span=13.8,
        )
    p.rule(x + 2, y + 14.7, x + 86, y + 14.7)
    for j, row in enumerate(chosen[:3]):
        v = y + 18 + j * 5.1
        n, c = inks[row.group]
        p.text(cols[0], v, row.key, 7, span=10, gid=f"row-{j}")
        p.dot(x + 12.3, v, 1.6, c, SHAPES[n])
        p.text(cols[1], v, labels[row.group], 7, "left", italic=example, span=16.8)
        for k, value in enumerate(row.values):
            p.text(cols[2 + k], v, str(value), 7, span=13, gid=f"value-{j}-{k}")
    remaining = [rs for rs in group(chosen, (2, 3)).values() if len(rs) > 1]
    if n <= 3 and remaining:
        same = " and ".join(r.key for r in remaining[0])
        msg = f"{same} match on all four measurements."
    elif n == 1:
        msg = "One record at this position in the first plot."
    elif remaining:
        msg = f"{len(remaining)} shared positions remain within this selection."
    else:
        msg = "The second plot separates every selected record."
    p.text(x + 2, y + 33, msg, 7, "left", bold=True, span=84)


def legend(p, top, labels, inks, example, count):
    total = sum(5 + p.s.extent(s, 7, False, example) for s in labels.values())
    note = f"n = {count}"
    total += p.s.extent(note, 7) + 4
    require(total <= p.w - 3, "Shorten group names.")
    x = (p.w - total) / 2
    p.text(x, top, note, 7, "left")
    x += p.s.extent(note, 7) + 4
    for name, display in labels.items():
        k, c = inks[name]
        p.dot(x + 1.6, top, 1.6, c, SHAPES[k])
        p.text(x + 4, top, display, 7, "left", italic=example)
        x += 5 + p.s.extent(display, 7, False, example)
