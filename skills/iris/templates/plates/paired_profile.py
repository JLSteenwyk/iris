"""Compare marginals with within-record differences, retaining every recorded position."""

from collections import Counter, defaultdict
from decimal import Decimal, DecimalException
from statistics import median

import art
import evidence_grid as grid
import iris_art
from canvas import (
    INK,
    MID,
    RULE,
    Canvas,
    allowed,
    finite,
    label,
    positive,
    require,
    scale,
    ticks,
    tint,
    unique,
)

# A tile is a cell of a discrete histogram. One cell always means one record.
TONE = "#314653"

OPTS = (
    "group",
    "groups",
    "fields",
    "labels",
    "limits",
    "difference_limits",
    "step",
    "unit",
    "measure",
    "italic",
    "focus",
)


def pair(values, name):
    require(isinstance(values, list) and len(values) == 2, f"Specify two {name}.")
    names = [label(v, name) for v in values]
    require(
        names == values and names[0] != names[1], f"Trim and distinguish both {name}."
    )
    return names


def columns(cfg):
    opt = cfg["paired_profile"]
    allowed(opt, OPTS, "paired profile")
    cols = [label(cfg["id"]), label(opt["group"]), *pair(opt["fields"], "fields")]
    names = pair(opt["labels"], "labels")
    if "iris_widths" in cfg:
        require(
            names == ["Sepal", "Petal"]
            and opt["measure"] == "Length"
            and opt["unit"] == "cm",
            "The iris key needs sepal and petal lengths in cm, in that order.",
        )
        cols.extend(pair(cfg["iris_widths"], "width fields"))
    require(
        len(cols) == len(set(cols)), "Use distinct ID, group and measurement columns."
    )
    require(cols[:2] == [cfg["id"], opt["group"]], "Trim ID and group field names.")
    return cols


def number(value, field):
    finite(value, field)
    try:
        v = Decimal(str(value))
        require(
            v.is_zero() or -12 <= v.adjusted() <= 12,
            "Rescale very large or small measurements for print.",
        )
        return v
    except DecimalException as err:
        raise ValueError(f"Check number in {field}.") from err


def fmt(v):
    return format(v, "f").replace("-", "−")


def limits(opt, name, values):
    bounds = opt[name]
    require(isinstance(bounds, list) and len(bounds) == 2, f"Set both {name}.")
    lo, hi = (number(v, name) for v in bounds)
    require(
        lo < hi and lo <= min(values) and hi >= max(values),
        f"{name} would clip data or zero.",
    )
    return lo, hi


def prepare(cfg, rows):
    key, category, a, b, *widths = columns(cfg)
    unique(rows, key)
    opt = cfg["paired_profile"]
    groups = opt["groups"]
    require(
        isinstance(groups, list)
        and groups
        and all(label(g) == g for g in groups)
        and len(set(groups)) == len(groups)
        and set(groups) == {r[category] for r in rows},
        "List every group exactly once in display order.",
    )
    require(type(opt.get("italic", False)) is bool, "Use true or false for italic.")
    for name in ["unit", "measure"]:
        label(opt[name])
    step = number(opt["step"], "recording increment")
    require(
        step > 0 and step.as_tuple().exponent >= -12,
        "Use a positive recording increment.",
    )
    data = {g: [] for g in groups}
    sizes = {}
    for row in rows:
        k = row[key]
        v = [None if row[f] in grid.MISSING else number(row[f], f) for f in [a, b]]
        require(
            all(
                x is None or (x.as_tuple().exponent >= -12 and x % step == 0) for x in v
            ),
            f"{k} is off the stated recording grid. Preserve source precision and check step.",
        )
        diff = None if None in v else v[0] - v[1]
        data[row[category]].append((k, (*v, diff)))
        if widths:
            require(
                all(x is None or x > 0 for x in v), "Iris lengths must be positive."
            )
            sizes[k] = [
                None if row[f] in grid.MISSING else positive(row[f], f) for f in widths
            ]
    for items in data.values():
        items.sort()
    complete = [
        (abs(vals[2]), k)
        for group in data.values()
        for k, vals in group
        if vals[2] is not None
    ]
    require(complete, "Need at least one complete pair.")
    vals = [
        v for group in data.values() for _, vs in group for v in vs[:2] if v is not None
    ]
    changes = [vs[2] for group in data.values() for _, vs in group if vs[2] is not None]
    domains = [
        limits(opt, "limits", vals),
        limits(opt, "difference_limits", [*changes, Decimal(0)]),
    ]
    focus = opt.get("focus")
    if focus == "closest":
        focus = min(complete)[1]
    elif focus is not None:
        require(
            label(focus) in {k for _, k in complete},
            "Focus must identify a complete pair.",
        )
    if widths:
        require(
            focus in sizes and None not in sizes[focus],
            "Select a focus record with both widths for the iris key.",
        )
    return data, domains, step, focus, sizes


def summaries(data):
    for group, items in data.items():
        differences = [vals[2] for _, vals in items if vals[2] is not None]
        counts = [sum(vals[i] is not None for _, vals in items) for i in range(2)]
        yield {
            "group": group,
            "records": len(items),
            "first": counts[0],
            "second": counts[1],
            "paired": len(differences),
            "positive": sum(v > 0 for v in differences),
            "equal": sum(v == 0 for v in differences),
            "negative": sum(v < 0 for v in differences),
            "median": median(differences) if differences else "",
        }


def describe(cfg, data, focus, illustrated):
    opt = cfg["paired_profile"]
    a, b = opt["labels"]
    unit = opt["unit"]
    groups = list(summaries(data))
    n = sum(s["paired"] for s in groups)
    npos = sum(s["positive"] for s in groups)
    neq = sum(s["equal"] for s in groups)
    total = sum(s["records"] for s in groups)
    lead = (
        f"The sepal is longer than the petal in {npos} of {n} complete pairs"
        if "iris_widths" in cfg
        else f"The difference is positive in {npos} of {n} complete pairs"
    )
    lead += (", with 1 tie." if neq == 1 else f", with {neq} ties.") if neq else "."
    selection = ""
    if focus is not None:
        group, vs = next((g, v) for g, t in data.items() for k, v in t if k == focus)
        ties = sum(
            t[2] is not None and abs(t[2]) == abs(vs[2])
            for items in data.values()
            for _, t in items
        )
        closest = (
            (
                " (closest to zero)"
                if ties == 1
                else f" (one of {ties} nearest zero, chosen by ID)"
            )
            if opt["focus"] == "closest"
            else ""
        )
        selection = f" Triangles identify {focus}, {group}{closest}. Its difference is {fmt(vs[0])} − {fmt(vs[1])} = {fmt(vs[2])} {unit}."
    missing = (
        f" Incomplete records ({total - n}) contribute only observed values. Counts follow the order above and below the line."
        if n < total
        else ""
    )
    parts = (
        " The flower is schematic. The two model outlines show the highlighted flower’s lengths and widths on a common scale. Their contours are illustrative."
        if illustrated
        else ""
    )
    summary = " ".join(
        f"{s['group']} had {s['positive']} positive out of {s['paired']} (median {fmt(s['median'])} {unit})."
        if s["paired"]
        else f"{s['group']} had no complete pairs."
        for s in groups
    )
    cap = (
        f"{opt['measure']} by {opt['group']}. Each tile represents one measurement or one paired difference. Stacks count exact matches at the recorded increment of {fmt(number(opt['step'], 'step'))} {unit}. "
        f"Differences use {a} minus {b} within the same record. The dashed line marks zero.{missing} {lead}{selection}{parts}"
    )
    alt = f"{opt['measure']}, {a} minus {b}. {lead} {summary}{selection}{parts}"
    return cap, alt


@art.component
def organ(p, x, y, length, width, sepal, color):
    """The full dimensional bounds are attained by the curve, not just its controls."""

    def path(coords, fill="none", edge=color):
        return p.curve(
            [(x + u * length, y + v * width / 2) for u, v in coords], fill, edge, 0.5
        )

    upper = [(0, 0), (0.22, -0.08), (0.42, -1), (0.72, -1)]
    upper += (
        [(0.90, -1), (1, -0.55), (1, 0)]
        if sepal
        else [
            (0.82, -1),
            (0.84, -0.82),
            (0.91, -0.83),
            (0.98, -0.80),
            (1, -0.36),
            (1, 0),
        ]
    )
    path(upper + [(u, -v) for u, v in upper[-2::-1]], tint(color, 0.21))
    for side in (-1, 1):
        for depth in [0.31, 0.63]:
            path(
                [
                    (0.16, 0),
                    (0.4, side * 0.17 * depth),
                    (0.67, side * depth),
                    (0.89, side * 0.73 * depth),
                ],
                edge=tint(color, 0.8),
            )
    path([(0.02, 0), (0.3, 0.02), (0.7, 0.02), (0.985, 0)])
    if sepal:
        path(
            [
                (0.14, 0),
                (0.29, -0.22),
                (0.52, -0.32),
                (0.68, 0),
                (0.51, 0.32),
                (0.29, 0.22),
                (0.14, 0),
            ],
            "white",
        )
        path(
            [
                (0.25, 0),
                (0.36, -0.10),
                (0.50, -0.17),
                (0.60, 0),
                (0.50, 0.17),
                (0.36, 0.10),
                (0.25, 0),
            ],
            iris_art.GOLD,
            "none",
        )
    return {
        "base": (x, y),
        "tip": (x + length, y),
        "top": (x + 0.72 * length, y - width / 2),
        "bottom": (x + 0.72 * length, y + width / 2),
    }


def flower(p, x, y, w, h):
    p.heading(x, y + 3.5, "Floral anatomy", x + w - 14)
    p.text(x + w, y + 3.5, "Schematic", p.s.small, "right", c=MID, italic=True)
    span = min(w * 0.69, (h - 9) / 1.56)
    points = iris_art.iris(p, x + w * 0.59 - span / 2, y + 7, span)
    for i, name in enumerate(("sepal", "petal")):
        color = p.s.role(("first", "second")[i])[0]
        u, v = points[name]
        at = y + 7 + span * (1.12 if not i else 0.04)
        p.line([(x, at + 2), (x + 9.5, at + 2), (u, v)], MID, 0.5)
        p.oval(u, v, 1.5, 1.5, color, "white", 0.55)
        p.text(x, at, name.capitalize(), p.s.small, "left", True)


def shapes(p, opt, data, sizes, focus, x, y, w, h):
    values = next(v[:2] for group in data.values() for k, v in group if k == focus)
    widths = sizes[focus]
    p.heading(x, y + 3.5, f"Flower {focus}", x + w - 13)
    p.text(x + w, y + 3.5, "Scaled", p.s.small, "right", c=MID, italic=True)
    span = min((w - 16) / float(max(values)), (h - 16) / (sum(widths) + 1.2))
    require(0.5 < span < w * 0.6, "Use cm for iris dimensions or widen the detail.")
    start = x + 1
    cy = y + 8
    tips = []
    for i in (1, 0):
        color = p.s.role(("first", "second")[i])[0]
        dy = widths[i] * span
        cy += dy / 2
        shape = organ(p, start, cy, float(values[i]) * span, dy, i == 0, color)
        tips.append(shape["tip"])
        p.text(x + w, cy - 1.8, opt["labels"][i], p.s.small, "right", True)
        p.text(
            x + w,
            cy + 1.6,
            f"{fmt(values[i])} × {fmt(Decimal(str(widths[i])))}",
            p.s.small,
            "right",
            span=14,
        )
        cy += dy / 2 + 1.1 * span
    # Each tip projects to the same ruler. Label the physical gap outside its ends.
    mid = (tips[0][1] + widths[1] * span / 2) + 0.55 * span
    if abs(tips[1][0] - tips[0][0]) > 0.65 and span > 3.4:
        lo, hi = sorted(t[0] for t in tips)
        for j, (tx, ty) in enumerate(tips):
            p.rule(
                tx,
                ty + (0.45 if not j else -0.45),
                tx,
                mid + (0.7 if not j else -0.7),
                MID,
                0.51,
                True,
            )
        p.rule(lo, mid, hi, mid, INK, 0.6)
        word = f"{fmt(abs(values[0] - values[1]))} {opt['unit']}"
        if lo - start > p.s.extent(word, p.s.small) + 1.5:
            p.text(lo - 1, mid, word, p.s.small, "right", True)
    p.rule(start, y + h - 3.3, start + span, y + h - 3.3, INK, 1.1)
    p.text(start + span + 1, y + h - 3.3, "1 " + opt["unit"], p.s.small, "left")
    p.text(x + w, y + h - 3.3, f"Length × width ({opt['unit']})", p.s.small, "right")


def counts(items, j):
    return Counter(v[j] for _, v in items if v[j] is not None)


def depth(items, j):
    return max(counts(items, j).values(), default=0)


def layout(opt, data, domains, s, art_on, key):
    compact = s.compact
    gap = 7
    body = s.width - 4
    rail = min(47, s.width * 0.26) if key and not compact else 0
    left = 2 + rail + (gap if rail else 0)
    available = s.width - 2 - left
    spans = [float(b - a) for a, b in domains]
    if compact:
        widths = [available, available]
    else:
        primary = (available - gap) * spans[0] / sum(spans)
        primary = max(64, min(primary, available - gap - 42))
        widths = [primary, available - gap - primary]
    pitch = min(
        (width - 3) * float(opt["step"]) / span
        for width, span in zip(widths, spans, strict=True)
    )
    require(
        pitch >= 0.72,
        "The recording grid is too fine at this width. Widen the panel or use a continuous plot.",
    )
    # Keep exactly one rectangle per observation and a visible gutter even at 89 mm.
    unit = min(
        s.min_dot + 0.2
        if s.journal.startswith("science")
        else (0.92 if compact else 1.13),
        pitch,
    )
    require(
        s.journal not in {"science", "science-art"} or unit - 0.16 >= s.min_dot,
        "Science marker minimum precludes this dense tile layout. Use a larger-symbol paired plot.",
    )
    rows = [
        [max(depth(items, 1), 1) + max(depth(items, 0), 1), max(depth(items, 2), 1)]
        for items in data.values()
    ]
    extra = (
        (43 if compact else 0)
        if key
        else (min(body / len(opt["stages"]) * 0.71, 31) + 22 if art_on else 0)
    )

    def height():
        return (
            extra
            + sum(15 if compact else 23 for _ in range(2 if compact else 1))
            + sum(
                (len(r) if compact else 1) * (6.7 if compact else 8)
                + (sum(r) if compact else max(r)) * unit
                for r in rows
            )
        )

    if height() > s.max_height - 0.5:
        room = (
            s.max_height
            - 0.5
            - extra
            - (30 if compact else 23)
            - (13.4 if compact else 8) * len(rows)
        )
        unit = min(unit, room / sum(sum(r) if compact else max(r) for r in rows))
    require(
        unit >= (s.min_dot + 0.16 if s.journal.startswith("science") else 0.66),
        "The stacks need more space. Split groups across figures or use a wider placement.",
    )
    return left, widths, unit, extra, max(height(), 90 if rail else 0)


def stack(p, items, j, project, y, unit, focus, field, group):
    color = (*[p.s.role(k)[0] for k in ("first", "second")], TONE)[j]
    direction = 1 if j == 0 else -1
    slots = defaultdict(int)
    for k, vs in sorted(items, key=lambda t: t[0] == focus):
        v = vs[j]
        if v is None:
            continue
        u = project(float(v))
        vpos = y + direction * (slots[v] + 0.5) * unit
        slots[v] += 1
        gid = p.record(
            k,
            u,
            vpos,
            float(v),
            kind="tile",
            field=field,
            group=group,
            panel=p.panels[-1],
            series=j,
        )
        edge = unit - 0.16
        p.box(u - edge / 2, vpos - edge / 2, edge, edge, color, "none", gid=gid)
        if k == focus:
            at = vpos + direction * (unit / 2 + 0.25)
            p.poly(
                [
                    (u, at),
                    (u - 0.65, at + direction * 1.05),
                    (u + 0.65, at + direction * 1.05),
                ],
                INK,
                "none",
            )


def render(s, cfg, rows, role):
    data, domains, step, focus, sizes = prepare(cfg, rows)
    opt = cfg["paired_profile"]
    art_on = role == "hybrid"
    key = bool(sizes and art_on)
    stats = list(summaries(data))
    left, widths, unit, extra, h = layout(
        {**opt, "stages": cfg.get("stages", [])}, data, domains, s, art_on, key
    )
    p = Canvas(s, h)
    p.profile_axes = []
    p.selected = focus
    if key:
        if s.compact:
            w = (s.width - 10) / 2
            flower(p, 2, 0, w, extra - 1)
            shapes(p, opt, data, sizes, focus, w + 8, 0, w, extra - 1)
        else:
            w = left - 9
            flower(p, 2, 0, w, h * 0.52)
            shapes(p, opt, data, sizes, focus, 2, h * 0.52 + 1, w, h * 0.48 - 1)
            p.rule(left - 3.5, 2, left - 3.5, h - 2)
    elif art_on:
        grid.overview(p, cfg)
    labels = opt["labels"]
    fields = opt["fields"]
    x, y = left, extra
    for col, ((lo, hi), width) in enumerate(zip(domains, widths, strict=True)):
        if y and (not col or s.compact):
            p.rule(2, y, s.width - 2, y, RULE)
        title = opt["measure"] if not col else f"{labels[0]} − {labels[1]}"
        p.heading(x, y + 3.5, f"{title} ({opt['unit']})", x + width)
        if not col:
            right = x + width
            for i, loc in [(0, "below"), (1, "above")]:
                word = f"{labels[i]} {loc}"
                span = s.extent(word, s.small)
                right -= span
                p.text(right, y + 3.5, word, s.small, "left")
                p.box(right - 2.5, y + 2.8, 1.4, 1.4, s.role(("first", "second")[i])[0])
                right -= 5
        else:
            if focus:
                at = x + width - s.extent(focus, s.small) - 2
                p.poly(
                    [(at, y + 4.25), (at - 0.7, y + 3), (at + 0.7, y + 3)], INK, "none"
                )
                p.text(x + width, y + 3.5, focus, s.small, "right", bold=True)
            elif width - s.extent(f"{title} ({opt['unit']})", bold=True) > 16:
                p.text(
                    x + width, y + 3.5, "Paired", s.small, "right", italic=True, c=MID
                )
        origin, end = x + 1.5, x + width - 1.5
        project = scale(float(lo), float(hi), origin, end)
        p.profile_axes.append(
            {
                "left_mm": origin,
                "right_mm": end,
                "low": float(lo),
                "high": float(hi),
                "tile_mm": unit - 0.16,
                "rows": [],
            }
        )
        top = y + (7.5 if s.compact else 8.2)
        for (group, items), st in zip(data.items(), stats, strict=True):
            upper, lower = max(depth(items, 1), 1), max(depth(items, 0), 1)
            differences = max(depth(items, 2), 1)
            layers = (
                (differences if col else upper + lower)
                if s.compact
                else max(upper + lower, differences)
            )
            base = (
                top
                + (4.8 if s.compact else 5.7)
                + (layers if col else upper + (layers - upper - lower) / 2) * unit
            )
            p.profile_axes[-1]["rows"].append(
                {
                    "group": group,
                    "base_mm": base,
                    "top_mm": top,
                    "bottom_mm": top + layers * unit + (6.7 if s.compact else 8),
                }
            )
            if col:
                p.rule(project(0), top + 4.3, project(0), base, MID, 0.57, True)
                text = (
                    f"Median {fmt(st['median'])}"
                    if st["paired"]
                    else "No complete pairs"
                )
                if s.compact and st["paired"]:
                    text = f"{st['positive']}/{st['paired']} positive     {text}"
                if s.compact:
                    p.text(
                        x,
                        top + 1,
                        f"{group}",
                        s.small,
                        "left",
                        True,
                        italic=opt.get("italic", False),
                    )
                if not s.compact:
                    p.text(
                        x,
                        top + 1,
                        f"{st['positive']}/{st['paired']} positive"
                        if st["paired"]
                        else "",
                        s.small,
                        "left",
                        c=MID,
                    )
                p.text(x + width, top + 1, text, s.small, "right", c=MID)
                stack(p, items, 2, project, base, unit, focus, "difference", group)
            else:
                p.text(
                    x,
                    top + 1,
                    group,
                    s.small,
                    "left",
                    True,
                    italic=opt.get("italic", False),
                )
                count = (
                    f"n = {st['records']}"
                    if st["paired"] == st["records"]
                    else f"{st['second']} / {st['first']}   ({st['paired']} pairs)"
                )
                p.text(x + width, top + 1, count, s.small, "right", c=MID)
                for j in [1, 0]:
                    stack(p, items, j, project, base, unit, focus, fields[j], group)
            p.rule(origin, base, end, base, INK, 0.51)
            top += layers * unit + (6.7 if s.compact else 8)
        limits_mm = (float(lo), float(hi))
        # For integer observations, avoid suggesting fractional precision.
        positions = None
        if step >= 1 and step == int(step):
            for n in (5, 4, 3, 2):
                candidate = ticks(limits_mm, n)
                if 2 <= len(candidate) <= 7 and all(v.is_integer() for v in candidate):
                    positions = candidate
                    break
        p.axis(origin, end, top + 1, limits_mm, positions=positions)
        p.profile_axes[-1]["axis_mm"] = top + 1
        if s.compact:
            y = top + 7.5
        else:
            x += width + 7
    p.check()
    grid.check_guides(p)
    return p, stats, *describe(cfg, data, focus, key)
