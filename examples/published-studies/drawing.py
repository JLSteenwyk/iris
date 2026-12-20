"""Vector artwork in physical coordinates for the three Iris studies."""

import itertools
import json
from math import atan2, cos, pi, radians, sin, sqrt

import numpy as np
from canvas import palette
from matplotlib.colors import to_hex, to_rgb

blue, rose, gold = palette("contrast_three")
ink, wine, ochre = palette("deep_three")
teal = palette("ink_pine_teal")[2]
muted = "#46576c"
rule = "#c2ced6"
white = "#ffffff"


def mix(a, b, f):
    return to_hex((1 - f) * np.array(to_rgb(a)) + f * np.array(to_rgb(b)))


def yeast(p, x, y, s):
    """An oblique budding cell. The two wall outlines meet at the neck."""

    def pt(a, b):
        return x + s * a, y + s * b

    def ellipse(a, b, w, h, c, ec="none", lw=0.35, angle=-29):
        return p.oval(*pt(a, b), s * w, s * h, c, ec, lw, angle=angle)

    def bez(q, fc, ec, lw):
        return p.curve([pt(*z) for z in q], fc, ec, lw)

    shell = [
        (-1, -10),
        (4, -12),
        (1, -17),
        (10, -20),
        (22, -24),
        (28, -13),
        (21, -6),
        (16, -1),
        (11, -3),
        (10, 1),
        (9, 15),
        (-12, 24),
        (-22, 13),
        (-32, 2),
        (-20, -14),
        (-1, -10),
    ]
    wall = bez(shell, "#c6ddea", ink, 0.68)
    for f in np.linspace(1, 0.06, 28):
        for a, b, w, h in ((-8, 4, 34, 26), (13, -12, 20, 15)):
            shade = ellipse(
                a + (f - 1) * 3,
                b + (f - 1) * 6,
                w * f,
                h * f,
                mix("#f7fcff", "#92bfd5", f**1.8),
            )
            shade.set_clip_path(wall)
    for u in np.arange(-29, 30, 1.04):
        stripe = p.line([pt(u - 7, 22), pt(u + 12, -24)], blue, 0.17)
        stripe.set_alpha(0.30)
        stripe.set_clip_path(wall)
    rng = np.random.default_rng(134)
    for a, b, w, h in ((-8, 4, 34, 26), (13, -12, 20, 15)):
        for _ in range(round(5 * w)):
            v = rng.uniform(0, pi * 2)
            r = rng.random() ** 0.4
            t = a + r * w * 0.48 * cos(v)
            u = b + r * h * 0.43 * sin(v)
            d = rng.uniform(0.13, 0.48)
            z = ellipse(t, u, d, d, mix(blue, white, 0.10 + 0.61 * rng.random()))
            z.set_clip_path(wall)
        for k in range(4):
            theta = np.linspace(0.18 + 0.13 * k, 1.78, 38)
            line = p.line(
                [
                    pt(
                        a + w * (0.48 - k * 0.022) * cos(v),
                        b + h * (0.47 - k * 0.023) * sin(v) - w * 0.14 * cos(v),
                    )
                    for v in theta
                ],
                blue,
                0.24,
            )
            line.set_clip_path(wall)
        ellipse(a - 4, b - h * 0.32, w * 0.29, h * 0.07, white)
    for a, b, w, h in [(-15, 3, 7, 4.6), (-9, 10, 5.6, 3.6)]:
        ellipse(a, b, w, h, "#eaf5fa", blue, 0.5, 36)
        ellipse(a, b, w * 0.71, h * 0.68, "#aecfdf", blue, 0.26, 36)
        ellipse(a - 0.35, b - 0.3, w * 0.51, h * 0.42, "#edf5fa", angle=36)
    for k in (0, 0.8, 1.6):
        bez(
            [(-1 + k, -10 - k * 0.5), (4, -9 - k), (10 + k, -4), (10 + k, 1 - k)],
            "none",
            blue,
            0.34,
        )
    bez(shell, "none", ink, 0.65)
    return {"bud": pt(15, -19), "neck": pt(6, -6.1), "scar": pt(-15, 3)}


def bird(p, x, y, s):
    """Bar-tailed godwit in sustained flight. Local coordinates are schematic."""

    def pt(a, b):
        return x + a * s, y + b * s

    def path(points, fc="none", ec="none", lw=0.28, gid=None, clip=None):
        obj = p.curve([pt(*z) for z in points], fc, ec, lw, gid=gid)
        if clip is not None:
            obj.set_clip_path(clip)
        return obj

    def line(points, col, lw=0.25, clip=None):
        obj = p.line([pt(*z) for z in points], col, lw)
        if clip is not None:
            obj.set_clip_path(clip)
        return obj

    # A rounded vane, from a buried base towards the exposed end. Vary the
    # shaft angle as each row wraps around the wing or closed tail.
    def vane(base, tip, width, fill, edge, shaft=None, clip=None, lw=0.24, gid=None):
        dx, dy = tip[0] - base[0], tip[1] - base[1]
        mag = sqrt(dx * dx + dy * dy)

        def v(t, w):
            return base[0] + t * dx - w * width * dy / mag, base[
                1
            ] + t * dy + w * width * dx / mag

        shape = path(
            [
                base,
                v(0.35, -0.77),
                v(0.95, -0.54),
                tip,
                v(0.94, 0.36),
                v(0.4, 0.56),
                base,
            ],
            fill,
            edge,
            lw,
            gid,
            clip,
        )
        if shaft:
            path(
                [v(0.14, -0.05), v(0.4, -0.08), v(0.65, -0.09), v(0.97, 0)],
                ec=shaft,
                lw=0.18,
                clip=clip,
            )
        return shape

    shell = "#fff7e6"
    down = "#f3e5cd"
    buff = "#cfb493"
    clay = "#ac8464"
    sepia = "#72503b"
    dusky = "#54453e"
    dark = "#302d32"
    # The two feet trail together, mostly obscured by the folded tail.
    toe = (3.5, 54.4)
    tail_tip = (9.9, 49.65)
    tail_root = (32.2, 42.0)
    eye = (84.6, 35.9)
    bill_root = (91, 38.2)
    bill_tip = (120, 38.35)
    wrist = (72, 20.1)
    shoulder = (64.8, 37.7)

    # The far wing is seen above the back. Taper its long primaries.
    far = path(
        [
            (34, 42),
            (38, 29),
            (24, 22),
            (17.5, 1.5),
            (32, 9),
            (45, 18),
            (53, 23),
            (57, 27),
            (61, 35),
            (61, 41),
        ],
        buff,
        dusky,
        0.39,
        "godwit-far-wing",
    )
    for j, (u, v) in enumerate(
        [
            (17.2, 1.1),
            (17.5, 3.2),
            (18, 6),
            (18.2, 9.2),
            (19.2, 12.5),
            (20.4, 16.2),
            (22, 19.5),
            (24.1, 22.1),
            (26.4, 24.3),
        ]
    ):
        vane(
            (53 - 0.8 * j, 23.3 + 0.93 * j),
            (u, v),
            3.8 - 0.06 * j,
            mix(dark, clay, j / 10),
            down,
            buff,
            lw=0.32,
        )
    for row in range(3):
        for i in range(9):
            base = (44 + row * 2 + i * 0.75, 22.5 + row * 3 + i * 0.87)
            vane(
                base,
                (base[0] - 13 + row, base[1] - 7 + i * 0.71),
                3.85,
                mix(sepia, buff, 0.22 + 0.04 * i),
                down,
                lw=0.23,
                clip=far,
            )

    path(
        [
            (32, 47.4),
            (21, 47.8),
            (14, 50.4),
            (9.1, 51.5),
            (7.6, 51.95),
            (7.1, 52.75),
            (7.4, 53.65),
            (13.5, 53.7),
            (21, 51.1),
            (30, 50.5),
        ],
        dark,
        ink,
        0.3,
        "godwit-feet",
    )
    for j in range(3):
        t = (toe[0] + j * 0.7, toe[1] - j * 0.76)
        path(
            [
                (14, 51.9 - j * 0.35),
                (9.5, 52.55 - j * 0.67),
                (5.5, 52.84 - j * 0.88),
                t,
                (7.1, 54.35 - j * 0.66),
                (9.7, 53.44 - j * 0.64),
                (14, 52.74 - j * 0.39),
            ],
            dark,
            ink,
            0.26,
            gid=f"godwit-toe-{j}",
        )
        path(
            [
                (t[0] + 1.85, t[1] - 0.57),
                (6.96, 53.6 - j * 0.82),
                (8.4, 53.20 - j * 0.66),
                (10, 53.04 - j * 0.59),
            ],
            ec="#958273",
            lw=0.19,
        )

    # Tail root and belly share the same junctions. Overlap the inner
    # feathers, then cover their bases with the rump. No transverse end cap.
    vent = (24.2, 51.4)
    path(
        [
            tail_tip,
            (16.5, 47.6),
            (23, 44.1),
            tail_root,
            (36, 43),
            (31, 49),
            vent,
            (16.8, 51.9),
            (15.1, 51.2),
            tail_tip,
        ],
        down,
        sepia,
        0.28,
        "godwit-tail",
    )
    for j, tip in enumerate([(11.2, 51.49), (10.2, 50.74), tail_tip, (12.4, 48.47)]):
        feather = vane(
            (31 + j * 0.55, 50.09 - j * 2.15),
            tip,
            2.95,
            mix("#ab886c", shell, 0.23 + j * 0.18),
            sepia,
            down,
            lw=0.20,
            gid=f"godwit-rectrix-{j}",
        )
        for k in range(7):
            u = 13.65 + k * 2.34 + j * 0.23
            v = 50.75 - j * 0.93 - k * (0.20 + j * 0.105)
            path(
                [
                    (u - 1, v - 1.9),
                    (u - 0.2, v - 0.7),
                    (u - 0.77, v + 0.15),
                    (u + 1.08, v + 1.4),
                    (u + 0.26, v + 1.19),
                    (u - 1.43, v + 0.43),
                    (u - 1, v - 1.9),
                ],
                dusky,
                clip=feather,
            )
        line(
            [(tip[0] + 0.63, tip[1] - 0.04), (25, 50.27 - j * 1.75)],
            down,
            0.13,
            clip=feather,
        )

    # Low forehead, long raised bill, full chest and unbroken belly.
    path(
        [
            (89, 37.0),
            (98, 38.7),
            (107, 38.9),
            bill_tip,
            (118.7, 39.65),
            (102, 39.65),
            (89.3, 40.25),
        ],
        dark,
        ink,
        0.36,
        "godwit-bill",
    )
    path(
        [
            (89.3, 37.1),
            (92, 37.75),
            (99, 38.4),
            (106.8, 38.82),
            (102, 38.96),
            (94, 39.3),
            (89.6, 40.1),
        ],
        "#e89378",
        dark,
        0.2,
    )
    line([(89.8, 38.5), (101, 38.92), (113, 38.96)], dark, 0.23)
    body = [
        tail_root,
        (41, 40),
        (52, 34.8),
        (67.5, 33.75),
        (77.4, 33.3),
        (84.3, 28.9),
        (91.8, 37.6),
        (90.9, 38.45),
        (90.9, 39.2),
        (91.65, 39.9),
        (88.4, 40.3),
        (84.4, 41.7),
        (80.4, 45.4),
        (75.5, 50.9),
        (64.6, 54.9),
        (49.1, 55.25),
        (38.3, 55.15),
        (31.1, 54.1),
        vent,
        (19, 50.55),
        (16.2, 48.9),
        tail_root,
    ]
    trunk = path(body, shell)
    path(
        [
            (19, 49),
            (43, 43.5),
            (64, 58.8),
            (88, 41),
            (90, 40),
            (92, 39),
            (93, 32),
            (57, 28),
            (28, 32),
            (19, 49),
        ],
        down,
        clip=trunk,
    )
    path(
        [
            (17, 47),
            (38, 39),
            (46, 45),
            (65, 44.2),
            (75, 44),
            (76, 39.3),
            (91, 38.4),
            (96, 29),
            (46, 27),
            (17, 47),
        ],
        buff,
        clip=trunk,
    )
    path(
        [(22, 50), (44, 54), (63, 56), (80, 45), (70, 58.7), (36, 58.5), (22, 50)],
        "#dec7ac",
        clip=trunk,
    )
    path(
        [(62, 35), (73, 39), (77.7, 30.5), (91, 36.7), (90, 30), (75, 29), (62, 35)],
        sepia,
        clip=trunk,
    )
    # Fine dark chevrons over the rump and flanks continue the tail pattern.
    for j in range(4):
        for i in range(11):
            a = 20.3 + i * 3.25 + j * 0.65
            b = 49.45 - j * 1.8 - 0.21 * (a - 22) + 0.22 * sin(i * 4 + j * 12)
            path(
                [
                    (a - 2, b - 0.7),
                    (a + 1, b - 1.7),
                    (a - 0.28, b + 0.1),
                    (a + 2, b + 0.42),
                    (a - 1, b + 0.4),
                    (a + 1, b - 1),
                    (a - 2, b - 0.7),
                ],
                dusky,
                clip=trunk,
            )
    for i in range(12):
        a = 25 + 3.12 * i
        b = 49 + 0.7 * sin(i) + 0.05 * (a - 30)
        path(
            [(a - 1.2, b - 3.6), (a + 1, b - 2.4), (a - 1, b - 0.8), (a + 1.8, b)],
            ec=mix(sepia, buff, i / 14),
            lw=0.29,
            clip=trunk,
        )
    rng = np.random.default_rng(927)
    for _ in range(460):
        a, b = rng.uniform(25, 92), rng.uniform(32, 55)
        col = sepia if rng.random() < (0.42 if b < 46 else 0.12) else white
        line([(a, b), (a - 1.7, b + 0.47)], col, 0.17, clip=trunk)
    path(
        [(72, 38.4), (78, 36.1), (84, 33.2), (90.4, 36.6)],
        ec=shell,
        lw=1.03,
        clip=trunk,
    )
    path(
        [(75.1, 38.1), (80, 37.8), (83.1, 35.2), bill_root],
        ec=dusky,
        lw=0.85,
        clip=trunk,
    )
    path(
        [(79.5, 39.6), (83.2, 38.8), (84.4, 37.4), (90, 38.6)],
        ec=shell,
        lw=0.57,
        clip=trunk,
    )
    path(body[:19], ec=dark, lw=0.46)
    p.oval(*pt(*eye), s * 2.28, s * 2.28, ink, shell, 0.34, gid="godwit-eye")
    p.oval(*pt(84.9, 35.55), s * 0.61, s * 0.61, white)
    line([(92, 37.95), (94.2, 38.23)], sepia, 0.31)

    for j in range(23):
        a = 65.2 + j * 0.98
        b = 36.65 - 0.06 * j
        path(
            [
                (a, b + 1.6),
                (a - 1, b + 1.65),
                (a - 1.42, b + 2.24),
                (a - 1.9, b + 2.55),
            ],
            ec="#9f805e",
            lw=0.25,
            clip=trunk,
        )
    # Near wing, from the axilla to the wrist. Dark barring recedes
    # into pale, separated primaries, with a distinct bend at the wrist.
    near = path(
        [
            (30, 42.2),
            (42, 36),
            (43, 18),
            (47.7, 4),
            (55.6, 5.8),
            (66.8, 15.1),
            wrist,
            (73.9, 25),
            (64.4, 28.9),
            shoulder,
            (57, 42.2),
            (45, 39.1),
            (30, 42.2),
        ],
        "#846953",
        dark,
        0.36,
        "godwit-near-wing",
    )
    tips = [
        (47.8, 1.05),
        (46.4, 3.45),
        (45.1, 6.1),
        (43.7, 8.9),
        (42.9, 12.1),
        (42.3, 15.4),
        (41.85, 18.6),
        (41.6, 21.6),
        (41.0, 24.3),
        (40.3, 26.8),
    ]
    for j, tip in enumerate(tips):
        vane(
            (71.9 - j * 1.15, 20.05 + j * 0.91),
            tip,
            4.8 - j * 0.13,
            mix(dark, buff, 0.08 + j * 0.056),
            shell,
            buff,
            lw=0.29,
        )
    for i in range(10):
        a = 41.1 - 1.02 * i
        b = 24 + i * 1.91
        vane(
            (63 - i * 0.34, 28.4 + i * 1.05),
            (a, b),
            3.63,
            mix(dusky, clay, i * 0.064),
            down,
            buff,
            lw=0.25,
        )
    for j in range(5):
        for i in range(11):
            v = i / 10
            a = 70 - 6 * v - 2.55 * j
            b = 20.5 + 16.4 * v - 0.51 * j
            end = (a - 10.3 - 0.36 * j, b - 8.6 + 12 * v)
            vane(
                (a, b),
                end,
                3.27,
                mix(dusky, buff, 0.38 * j / 5 + 0.17 * v),
                down,
                clip=near,
                lw=0.23,
            )
    path(
        [
            wrist,
            (73.9, 25),
            (64.4, 28.9),
            shoulder,
            (60.4, 39.8),
            (55, 38.9),
            (51, 39.5),
            (53, 32),
            (61, 25),
            wrist,
        ],
        dusky,
    )
    for j in range(17):
        v = j / 16
        a = 71.3 - 7.61 * sin(v * 1.64)
        b = 20.5 + 17 * v
        for k in range(7):
            u = a - 2.65 * k + 0.35 * cos(j) + 0.33 * sin(j * 3 + k * 5)
            z = b + (0.37 - 1.3 * v) * k + 0.24 * sin(j + k * 3)
            path(
                [
                    (u - 2.6, z - 0.61),
                    (u - 1.64, z + 0.56),
                    (u - 0.71, z - 1.2),
                    (u + 0.53, z + 0.29),
                    (u - 0.3, z - 0.71),
                    (u - 2.08, z + 1.14),
                    (u - 2.6, z - 0.61),
                ],
                fc=mix(down, sepia, 0.024 * k * k + 0.035 * sin(j * k)),
                clip=near,
            )
    for i in range(9):
        u = 41 + i * 2.5
        vane(
            (u + 3, 36.45 + 0.9 * sin(i)),
            (u - 3, 39.84 + 0.71 * sin(i)),
            2.4,
            mix(sepia, buff, 0.18 + 0.08 * cos(i)),
            buff,
            clip=near,
            lw=0.23,
        )
    path([wrist, (73.9, 25), (64.4, 28.9), shoulder], ec=dark, lw=0.47)
    return {
        k: pt(*v)
        for k, v in [
            ("tail", tail_tip),
            ("tail_root", tail_root),
            ("toes", toe),
            ("eye", eye),
            ("bill", bill_tip),
            ("bill_root", bill_root),
            ("wrist", wrist),
        ]
    }


def globe(p, x, y, r, source):
    """Pacific-centred orthographic locator. Close cut coastlines along the horizon."""

    def proj(lon, lat):
        l = radians(lon + 171)
        u = radians(lat)
        a = radians(12)
        return (
            cos(u) * sin(l),
            cos(u) * cos(l) * sin(a) - sin(u) * cos(a),
            sin(a) * sin(u) + cos(a) * cos(u) * cos(l),
        )

    def px(v):
        return x + r * v[0], y + r * v[1]

    p.oval(x, y, 2 * r, 2 * r, "#e9f2f6")
    for item in json.loads(source.read_text())["features"]:
        ring = [proj(*pt) for pt in item["geometry"]["coordinates"][0][:-1]]
        if not any(c >= 0 for _, _, c in ring):
            continue
        k = next(i for i, q in enumerate(ring) if q[2] >= 0)
        ring = ring[k:] + ring[: k + 1]
        pts = []
        for u, v in itertools.pairwise(ring):
            if u[2] >= 0:
                pts.append(px(u))
            if (u[2] < 0) != (v[2] < 0):
                t = u[2] / (u[2] - v[2])
                rad = atan2(u[1] + t * (v[1] - u[1]), u[0] + t * (v[0] - u[0]))
                if v[2] < 0:
                    start = rad
                else:
                    arc = (rad - start + pi) % (2 * pi) - pi
                    pts.extend(
                        px((cos(j), sin(j)))
                        for j in np.linspace(start, start + arc, 2 + int(abs(arc) * 55))
                    )
        if len(pts) > 2:
            p.poly(pts, "#9db9c3", "#628292", 0.19)
    for i in range(-180, 180, 20):
        for path in (
            [proj(i, t) for t in range(-90, 91)],
            [proj(t, i) for t in range(-360, 1)] if abs(i) < 90 else [],
        ):
            seg = []
            for v in path + [(0, 0, -1)]:
                if v[2] >= 0:
                    seg.append(px(v))
                else:
                    if len(seg) > 1:
                        p.line(seg, "white", 0.27)
                    seg = []
    p.oval(x, y, r * 2, r * 2, "none", "#70909f", 0.43)
    return px(proj(-164, 59)), px(proj(175.55, -37.2))


def transit(p, x, y, r, row):
    """Projected stellar disc, chord and mid-transit silhouette in stellar radii."""
    b = float(row["impact"])
    k = float(row["rp_over_rstar"])
    for u in np.linspace(1, 0.015, 42):
        p.oval(x, y, 2 * r * u, 2 * r * u, mix("#fff4c6", "#e18a49", u**3.2))
    p.oval(x, y, r * 2, r * 2, "none", "#b56d42", 0.4)
    p.rule(x - r, y, x + r, y, "#946548", 0.39, True)
    h = r * sqrt(1 - b * b)
    p.rule(x - h, y - b * r, x + h, y - b * r, ink, 0.53, gid="chord-" + row["planet"])
    p.oval(x, y - r * b, 2 * k * r, 2 * k * r, ink, gid="silhouette-" + row["planet"])
    return x, y - r * b
