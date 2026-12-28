"""Native millimetre panels for an overview, aligned estimates or a mixed figure."""

from math import isclose

import art
from canvas import (
    INK,
    MID,
    RULE,
    Canvas,
    allowed,
    finite,
    label,
    num,
    require,
    scale,
    shade,
    tint,
    unique,
)

KINDS = {"paired", "matrix", "interval", "point"}
MISSING = {"", "NA"}


def fields(panel):
    kind = panel["kind"]
    require(kind in KINDS, f"Unknown quantitative panel {kind!r}.")
    names = panel["fields"]
    require(isinstance(names, list) and names, "Use a list of fields.")
    require(
        all(name == label(name) for name in names), "Trim field names before matching."
    )
    if kind != "matrix":
        n = {"point": 1, "paired": 2, "interval": 3}[kind]
        require(len(names) == n, f"{kind} requires {n} fields.")
    require(len(set(names)) == len(names), "Repeated field in a panel.")
    return [label(v, "field") for v in names]


def prepare(panel, rows):
    """Validate before allocating space. Blank estimates are never treated as zero."""
    kind = panel["kind"]
    names = fields(panel)
    allowed(
        panel,
        {"kind", "title", "fields", "unit", "limits", "digits"}
        | {
            "interval": {"interval", "reference", "show_values"},
            "point": {"reference", "show_values"},
            "paired": {"labels", "show_complete"},
            "matrix": {"labels", "center"},
        }[kind],
        "panel",
    )
    for key in ["title", "unit"]:
        label(panel[key], key)
    if kind == "interval":
        label(panel["interval"], "meaning of interval")
    if kind in ("paired", "matrix"):
        names_shown = panel["labels"]
        require(
            isinstance(names_shown, list) and len(names_shown) == len(names),
            "Supply one label per field.",
        )
        require(
            len({label(v) for v in names_shown}) == len(names),
            "Define distinct column labels.",
        )
    require(
        type(panel.get("show_values", False)) is bool,
        "show_values must be true or false.",
    )
    require(type(panel.get("show_complete", False)) is bool, "show_complete must be true or false.")
    digits = panel.get("digits", 1)
    require(type(digits) is int and 0 <= digits <= 6, "Use 0–6 digits.")
    series = []
    for row in rows:
        values = [None if row[k] in MISSING else finite(row[k], k) for k in names]
        if kind == "interval" and any(v is not None for v in values):
            require(
                None not in values and values[1] <= values[0] <= values[2],
                "Intervals require estimate, lower and upper endpoints in that order. Check missing values.",
            )
        series.append(values)
    if kind == "paired":
        require(
            any(None not in vs for vs in series),
            "A paired comparison needs at least one complete pair.",
        )
    all_values = [v for vs in series for v in vs if v is not None]
    require(all_values, f"No measurements for {panel['title']}.")
    limits = panel["limits"]
    require(isinstance(limits, list) and len(limits) == 2, "Supply two scale limits.")
    lo, hi = [finite(v, "limit") for v in limits]
    require(
        lo < hi and lo <= min(all_values) <= max(all_values) <= hi,
        f"Scale cuts off evidence in {panel['title']}. Widen the limits.",
    )
    if "center" in panel:
        mid = finite(panel["center"], "center")
        require(
            lo < mid < hi and isclose(mid - lo, hi - mid),
            "Use symmetric limits around the matrix center.",
        )
    if "reference" in panel:
        require(
            lo <= finite(panel["reference"], "reference") <= hi,
            "Reference outside limits.",
        )
    return series


@art.component
def maize(p, x, y, size, color, flip=1):
    """Schematic young maize shoot. Cubic blades return to the same stem node."""

    def at(u, v):
        return x + flip * size * u, y - size * v

    edge = shade(color, 0.67)
    p.poly(
        [at(-0.017, 0), at(-0.01, 0.49), at(0.01, 0.49), at(0.017, 0)],
        tint(color, 0.6),
        edge,
        0.55,
    )

    def blade(d, z, side, u, v, a, b, s, t):
        return [
            at(0, z),
            at((u + d) * side, v - d * 0.48),
            at((a + d * 0.4) * side, b - d),
            at(s * side, t),
        ]

    for points in [
        (0.46, -1, 0.03, 0.72, 0.06, 0.88, 0.035, 1),
        (0.41, 1, 0.03, 0.64, 0.14, 0.82, 0.21, 0.86),
        (0.35, -1, 0.09, 0.61, 0.24, 0.72, 0.29, 0.56),
        (0.28, 1, 0.06, 0.49, 0.26, 0.63, 0.32, 0.45),
        (0.20, -1, 0.07, 0.43, 0.31, 0.48, 0.33, 0.29),
        (0.13, 1, 0.09, 0.32, 0.24, 0.38, 0.27, 0.18),
    ]:
        z, side = points[:2]
        outer, inner, mid = [blade(d, *points) for d in (-0.038, 0.038, 0)]
        p.curve(outer + inner[-2::-1], tint(color, 0.37), edge, 0.55)
        p.curve(mid + inner[-2::-1], tint(color, 0.84), "none")
        if size > 21:
            # The highlight tapers with the blade, leaving the outer contour intact.
            thin = blade(-0.016, *points)
            p.curve(thin + mid[-2::-1], tint(color, 0.12), "none")
        p.curve(mid, ec=edge, lw=0.51)
        # A sheath joins the alternating blades to the central shoot.
        p.curve(
            [
                at(-side * 0.014, z - 0.083),
                at(-side * 0.005, z - 0.038),
                at(side * 0.019, z - 0.018),
                at(side * 0.028, z + 0.045),
            ],
            ec=edge,
            lw=0.51,
        )
    return {"base": at(0, 0), "tip": at(-0.035, 1)}


def motif(p, name, x, y, size):
    """Add a subject-specific vector drawing here. All distances are millimetres."""
    first, second, green = (p.s.role(k)[0] for k in ("first", "second", "plant"))
    if name in ("bud", "opening", "expanded"):
        art.shoot(p, x, y, size, name, green)
    elif name == "cell":
        art.cell(p, x, y, size, first, second, green)
    elif name == "mitochondrion":
        art.mitochondrion(p, x, y, size, second, -18)
    elif name == "chromosome":
        art.chromosome(p, x, y, size * 0.78, first)
    elif name == "leaf":
        art.leaf(p, x - size * 0.43, y + size * 0.14, size * 0.9, green, -18)
    elif name in ("maize", "pot", "height"):
        h = size * 0.84
        base = y + h * 0.48
        if name == "pot":
            base -= h * 0.2
            p.oval(x, base - 0.035 * h, 0.96 * h, 0.105 * h, "#996f4b", "#70543d", 0.55)
            for side in (-1, 1):
                maize(p, x + side * h * 0.275, base, h * 0.77, green, side)

            def pos(a, b):
                return x + a * h, base + b * h

            p.poly(
                [pos(-0.45, 0), pos(0.45, 0), pos(0.34, 0.28), pos(-0.34, 0.28)],
                "#e8d6ba",
                "#70543d",
                0.55,
            )
            p.poly(
                [pos(0.26, 0), pos(0.45, 0), pos(0.34, 0.28), pos(0.21, 0.28)],
                "#cfb394",
                "none",
            )
            p.box(*pos(-0.48, -0.035), 0.96 * h, 0.085 * h, "#cca57b", "#70543d", 0.55)
            p.rule(*pos(-0.28, 0.08), *pos(-0.25, 0.24), "white", 0.85)
        else:
            tips = maize(p, x, base, h, green)
            if name == "height":
                xx = x + 0.46 * h
                for anchor in tips.values():
                    p.rule(anchor[0] + 0.45, anchor[1], xx + 1.2, anchor[1], MID, 0.56)
                p.rule(xx, base, xx, base - h, INK, 0.75)
                for i in range(1, 10):
                    p.rule(
                        xx,
                        base - i * h / 10,
                        xx + (0.95 if i == 5 else 0.5),
                        base - i * h / 10,
                        INK,
                        0.55,
                    )
    else:
        raise ValueError(
            f"Unknown drawing {name!r}. Define it in motif() or use a supported subject."
        )


def overview(p, spec):
    stages = spec["stages"]
    n = len(stages)
    slot = (p.w - 4) / n
    size = min(slot * 0.71, 31)
    center = 10 + size / 2
    p.heading(2, 3.4, label(spec["overview"]), p.w - 24)
    p.text(p.w - 2, 3.4, "Schematic", p.s.small, "right", c=MID, italic=True)
    for i, stage in enumerate(stages):
        allowed(stage, ("drawing", "label"), "stage")
        x = 2 + slot * (i + 0.5)
        motif(p, stage["drawing"], x, center, size)
        lines = p.s.wrap(label(stage["label"]), slot - 2, p.s.body, False, lines=2)
        p.text(x, 15 + size, lines)
        if i and spec.get("arrows", False):
            end = x - slot / 2 + 2.8
            p.rule(end - 5.6, center, end, center, MID, 0.72)
            p.line(
                [(end - 1.4, center - 1.15), (end, center), (end - 1.4, center + 1.15)],
                MID,
                0.72,
            )
    return size + 22


def mark(p, key, col, value, x, y, **extra):
    return p.record(
        key,
        x,
        y,
        value,
        kind="matrix" if "column" in extra else "estimate",
        field=col,
        panel=p.panels[-1],
        **extra,
    )


def formatted(v, panel):
    digits = panel.get("digits", 1)
    word = num(v, digits, sign=panel.get("center", panel.get("reference")) == 0)
    if "digits" in panel:
        prefix = "+" if word.startswith("+") else ""
        word = prefix + f"{v:.{digits}f}".replace("-", "−")
    printed = float(word.replace("−", "-"))
    for ref in {0, panel.get("reference"), panel.get("center")} - {None}:
        require(
            not (v != float(ref) and printed == float(ref)),
            "Rounding hides a difference from the reference. Increase digits.",
        )
    return word


def matrix(p, panel, values, keys, x, end, top, ys, step):
    cols = panel["fields"]
    dx = (end - x) / len(cols)
    lo, hi = map(float, panel["limits"])
    mid = float(panel.get("center", lo))
    first, second = (p.s.role(role)[0] for role in ("first", "second"))
    for j, col in enumerate(cols):
        cx = x + dx * (j + 0.5)
        p.text(cx, top + 6, panel["labels"][j], p.s.small, span=dx - 0.3)
        for i, (key, y) in enumerate(zip(keys, ys, strict=True)):
            v = values[i][j]
            if v is None:
                fill, word = "#f1f2f3", "—"
            else:
                f = (v - mid) / (hi - mid) if v >= mid else (mid - v) / (mid - lo)
                fill = tint(first if v >= mid else second, 0.065 + 0.51 * f)
                word = formatted(v, panel)
            gid = mark(p, key, col, v, cx, y, column=j + 1)
            p.box(
                cx - dx / 2 + 0.12,
                y - step / 2 + 0.12,
                dx - 0.24,
                step - 0.24,
                fill,
                "none",
                gid=gid,
            )
            p.text(cx, y, word, p.s.small, span=dx - 0.35)
    base = ys[-1] + step / 2
    if "center" in panel:
        left = panel["limits"][0]
        right = panel["limits"][1]
        for j in range(40):
            u = (j + 0.5) / 20 - 1
            p.box(
                x + j * (end - x) / 40,
                base + 2.2,
                (end - x) / 40 + 0.01,
                1.7,
                tint(first if u >= 0 else second, 0.065 + 0.51 * abs(u)),
                "none",
            )
        for v, f, align in [
            (left, 0, "left"),
            (mid, 0.5, "center"),
            (right, 1, "right"),
        ]:
            p.text(
                x + f * (end - x),
                base + 5.7,
                num(float(v), panel.get("digits", 1), sign=mid == 0),
                p.s.small,
                align,
            )
    p.text((x + end) / 2, base + 9.4, panel["unit"], span=end - x)


def estimates(p, panel, values, keys, x, end, top, ys, step, choices):
    kind = panel["kind"]
    start, stop = x + 3, end - 3
    lo, hi = map(float, panel["limits"])
    direct = kind == "paired" and choices.get("labels") == "direct"
    if direct:
        # Preserve the exact axis when the data already leave room for names.
        # Otherwise inset symmetrically. Never nudge an individual endpoint.
        margin = (
            max(p.s.extent(name, p.s.small) for name in panel["labels"]) + p.s.min_dot / 2 + 1.15
        )
        check_x = scale(lo, hi, start, stop)
        if any(
            not x + margin <= check_x(v) <= end - margin
            for vs in values
            for v in vs
            if v is not None
        ):
            start, stop = x + margin, end - margin
        require(
            stop - start >= 17, "Direct labels need more space. Widen the plate or use labels=key."
        )
    if panel.get("show_values"):
        words = ["—" if row[0] is None else formatted(row[0], panel) for row in values]
        stop -= max(p.s.extent(word, p.s.small) for word in words) + 1.3
        require(stop - start >= 17, "Widen the panel or omit the direct value column.")
        for y, word in zip(ys, words, strict=True):
            p.text(end, y, word, p.s.small, "right")
    project = scale(lo, hi, start, stop)
    yaxis = ys[-1] + step / 2 + 1
    if kind == "paired":
        require(
            p.s.role("first")[1] != p.s.role("second")[1],
            "Use distinct symbol shapes for paired endpoints.",
        )
        a, b = panel["labels"]
        right = x
        if not direct:
            right = p.key(start, top + 6, "first", a)
            right = p.key(right + 1.4, top + 6, "second", b)
            require(
                right <= end + 2,
                "Shorten paired labels or widen the panel.",
            )
        if panel.get("show_complete"):
            count = sum(None not in vs for vs in values)
            p.text(
                end,
                top + 6,
                f"{count} of {len(values)} complete",
                p.s.small,
                "right",
                c=MID,
                span=end - right,
            )
    elif kind == "interval":
        p.text(x, top + 6, panel["interval"], p.s.small, "left", c=MID, span=end - x)
    if "reference" in panel:
        u = project(float(panel["reference"]))
        for y, vs in zip(ys, values, strict=True):
            if vs[0] is not None:
                p.rule(u, y - step / 2, u, y + step / 2, MID, 0.57, True)
    for i, (key, y, vs) in enumerate(zip(keys, ys, values, strict=True)):
        if i:
            p.rule(start, y - step / 2, stop, y - step / 2, "#e2e4e6", 0.5)
        if all(v is None for v in vs):
            gid = mark(p, key, panel["fields"][0], None, (start + stop) / 2, y)
            p.text((start + stop) / 2, y, "—", p.s.small, gid=gid)
            continue
        if kind == "interval":
            v, lower, upper = vs
            for a in (lower, upper):
                p.rule(project(a), y - 1, project(a), y + 1, MID, 0.66)
            p.rule(
                project(lower),
                y,
                project(upper),
                y,
                MID,
                0.84,
                gid=f"range-{p.panels[-1]}-{i + 1}",
            )
        offset = 0
        if kind == "paired" and None not in vs:
            if abs(project(vs[0]) - project(vs[1])) < p.s.min_dot + 0.5:
                offset = (p.s.min_dot + 0.4) / 2
            light = choices.get("lines") == "light"
            p.rule(
                project(vs[0]),
                y - offset,
                project(vs[1]),
                y + offset,
                "#767676" if light else MID,
                0.55 if light else 0.67,
                gid=f"pair-{p.panels[-1]}-{i + 1}",
            )
        for j, v in enumerate(vs if kind == "paired" else vs[:1]):
            if v is None:
                continue
            color, shape = p.s.role("first" if j == 0 else "second")
            yy = y + offset * (2 * j - 1)
            extra = {"lower": vs[1], "upper": vs[2]} if kind == "interval" else {}
            gid = mark(p, key, panel["fields"][j], v, project(v), yy, **extra)
            p.dot(project(v), yy, p.s.min_dot + 0.08, color, shape, gid=gid)
            if direct:
                left = vs[1 - j] is None or v < vs[1 - j] or (vs[0] == vs[1] and j == 0)
                gap = p.s.min_dot / 2 + 0.95
                p.text(
                    project(v) + (-gap if left else gap),
                    yy,
                    panel["labels"][j],
                    p.s.small,
                    "right" if left else "left",
                    gid=f"direct-{gid}",
                )
    p.axis(start, stop, yaxis, (lo, hi), panel["unit"])


def bands(style, row_w, panels, choices=None):
    """Pack consecutive panels without changing type or clipping the evidence."""
    available = style.width - 4 - row_w
    direct = (choices or {}).get("labels") == "direct"

    def space(panel):
        return 25 + 2 * max(style.extent(s, style.small) for s in panel["labels"])

    if direct:
        # Keep other panels and axes in their original positions whenever the
        # ordinary layout already has room for the endpoint names.
        standard = list(bands(style, row_w, panels))
        if all(
            panels[j]["kind"] != "paired" or end - x >= space(panels[j])
            for j, x, end, _ in standard
        ):
            yield from standard
            return
    widths = []
    for panel in panels:
        needed = style.extent(panel["title"], bold=True) + 6
        kind = panel["kind"]
        if kind == "matrix":
            needed = max(needed, len(panel["fields"]) * 9.1)
        elif kind == "paired":
            needed = max(
                needed, sum(style.extent(s, style.small) for s in panel["labels"]) + 11
            )
            if direct:
                needed = max(needed, space(panel))
        elif kind == "interval":
            needed = max(needed, style.extent(panel["interval"], style.small) + 1)
        widths.append(max(needed, 32, style.extent(panel["unit"]) + 1))
    rows = []
    for i, width in enumerate(widths):
        require(
            width <= available,
            "Single panel too wide. Use a larger placement or shorten labels.",
        )
        if (
            not rows
            or sum(widths[j] for j in rows[-1]) + 5 * len(rows[-1]) + width > available
        ):
            rows.append([])
        rows[-1].append(i)
    for row in rows:
        gap = (available - sum(widths[j] for j in row) - 5 * (len(row) - 1)) / len(row)
        x = 2 + row_w
        for j in row:
            yield j, x, x + widths[j] + gap, j == row[0]
            x += widths[j] + gap + 5


def render(style, cfg, rows, role, choices=None):
    overview_on = role != "results"
    panels = cfg.get("panels", []) if role != "overview" else []
    if overview_on:
        stages = cfg["stages"]
        require(
            isinstance(stages, list) and 1 <= len(stages) <= 4,
            "Specify one to four stages.",
        )
        require(type(cfg.get("arrows", False)) is bool, "arrows must be true or false.")
    if panels:
        unique(rows, cfg["id"])
        keys = [label(r[cfg["id"]]) for r in rows]
        series = [prepare(panel, rows) for panel in panels]
        row_w = max(style.extent(k, style.small, True) for k in [*keys, cfg["id"]]) + 3
        plan = list(bands(style, row_w, panels, choices))
    else:
        plan = []
    y = 0
    if overview_on:
        y = min((style.width - 4) / len(stages) * 0.71, 31) + 22
    step = 6.25 if style.compact else 7.15
    band_h = step * len(rows) + 25
    height = y + sum(start for _, _, _, start in plan) * band_h
    p = Canvas(style, height)
    if overview_on:
        y = overview(p, cfg)
    for j, x, end, start in plan:
        panel = panels[j]
        if start:
            if j:
                y += band_h
            if y:
                p.rule(2, y, style.width - 2, y, RULE)
            top = y + 4
            ys = [top + 9.7 + (i + 0.5) * step for i in range(len(keys))]
            p.text(
                2,
                top + 6,
                cfg["id"],
                style.small,
                "left",
                True,
                gid=f"row-keys-{j + 1}",
            )
            for key, cy in zip(keys, ys, strict=True):
                p.text(2, cy, key, style.small, "left", True)
        p.heading(x, top, panel["title"], end)
        if panel["kind"] == "matrix":
            matrix(p, panel, series[j], keys, x, end, top, ys, step)
        else:
            estimates(p, panel, series[j], keys, x, end, top, ys, step, choices or {})
    p.check()
    check_guides(p)
    return p


def check_guides(p):
    """Flag a straight guide through a label even when neither overlaps another label."""
    renderer = p.fig.canvas.get_renderer()
    interiors = [
        (t.get_text(), t.get_window_extent(renderer).expanded(0.96, 0.72))
        for t in p.labels
    ]
    for line in p.ax.lines:
        path = line.get_path().transformed(line.get_transform())
        for text, area in interiors:
            if path.intersects_bbox(area, filled=False):
                raise ValueError(
                    f"A guide crosses {text!r}. Move the label or reflow the panel."
                )
