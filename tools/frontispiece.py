"""Draw the landing page's schematic iris. The plate is original, not a measured outline."""

import csv
from math import cos, pi, sin
from pathlib import Path
from random import Random

INK = "#0a2b66"
BLUE = "#153591"
LIGHT = "#faf9f2"


def number(v):
    return f"{v:.1f}".removesuffix(".0")


def coords(values):
    return " ".join(map(number, values))


def path(d, fill="none", stroke=INK, width=1, opacity=1):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity}"/>'


def curve(rail):
    return "M" + coords(rail[:2]) + "C" + coords(rail[2:])


def bezier(rail, t):
    a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3
    return tuple(a * x + b * y + c * z + d * w for x, y, z, w in (rail[::2], rail[1::2]))


def interp(samples, u):
    """Smooth the envelope through the hand-placed ribs."""
    i = min(len(samples) - 2, int(u))
    t = u - i
    p, q, r, s = (
        samples[max(i - 1, 0)],
        samples[i],
        samples[i + 1],
        samples[min(i + 2, len(samples) - 1)],
    )
    return tuple(
        y + 0.5 * t * (z - x + t * (2 * x - 5 * y + 4 * z - w + t * (3 * (y - z) + w - x)))
        for x, y, z, w in zip(p, q, r, s)
    )


def fan(rng, ribs, n, tone="indigo", ruffle=1, edge=INK):
    """One folded surface. Vary the nib pressure and direction of individual veins."""
    ribs = [r if len(r) == 9 else (*r, 0.5) for r in ribs]
    rails = []
    phase = rng.random() * 5
    for j in range(n + 1):
        u = (len(ribs) - 1) * j / n
        *p, depth = interp(ribs, u)
        if j not in (0, n):
            amount = ruffle * (
                sin(phase + u * 6) * 1.12 + cos(15 * u) * 0.94 + rng.uniform(-0.68, 0.68)
            )
            p[-1] += amount
            p[-2] += amount * sin(phase + u * 3)
            p[4] += rng.uniform(-0.9, 0.9)
            p[5] += rng.uniform(-0.9, 0.9)
        rails.append((p, depth))
    silhouette = curve(rails[0][0]) + "L" + coords([v for p, _ in rails[1:] for v in p[-2:]])
    last = rails[-1][0]
    silhouette += "C" + coords(last[4:6] + last[2:4] + last[:2]) + "Z"
    margin = tone != "ivory"
    fragments = [path(silhouette, f"url(#{tone})", edge if margin else "none", 0.9)]
    if tone == "ivory":
        fragments.append('<g opacity=".7">')
    for j, (p, depth) in enumerate(rails):
        if j in (0, n):
            continue
        x, y = bezier(p, 0.32)
        w = 0.27 + max(0, depth) * 1.5
        width = w * rng.uniform(0.55, 1.2)
        pigment = rng.choice([INK, INK, "#0a3992", "#1b4cc2"]) if tone != "stem" else "#113b68"
        if (depth < 0.45 and j % 3 == 0) or j % 13 == 8:
            pigment = LIGHT
            width = max(width, 0.6)
        fragments.append(
            path(curve(p), "none", pigment, number(width), round(rng.uniform(0.47, 0.94), 2))
        )
        # Taper the second pass short of the outer margin.
        if j % 3 == 1:
            t = rng.uniform(0.42, 0.96)
            x1, y1 = bezier(p, t)
            dx = (p[4] - p[0]) * 0.01
            dy = (p[5] - p[1]) * 0.01
            fragments.append(
                path(
                    "M"
                    + coords([x, y])
                    + "Q"
                    + coords([*bezier(p, (0.32 + t) * 0.5), x1 + dy, y1 - dx]),
                    "none",
                    pigment,
                    0.45,
                    0.65,
                )
            )
    if margin:
        fragments.append(path(silhouette, "none", edge, 0.76))
    else:
        fragments.append("</g>")
        spots = Random(len(rails))
        for p, _ in rails[3:-3:2]:
            x, y = p[-2:]
            dx, dy = (x - p[4]), (y - p[5])
            k = spots.uniform(0.12, 0.86)
            m = spots.uniform(0.07, 0.22)
            fragments.append(
                path(
                    "M"
                    + coords([*bezier(p, 0.63)])
                    + "Q"
                    + coords([x + spots.uniform(-5, 5), y, x + dx * k, y + dy * k]),
                    "none",
                    spots.choice([INK, LIGHT, LIGHT, BLUE]),
                    number(spots.uniform(0.4, 1.5)),
                    0.74,
                )
            )
            for j in range(3):
                t = 1 - spots.uniform(-m, 0.23)
                xx, yy = bezier(p, t)
                fragments.append(
                    path(
                        "M" + coords([xx, yy]) + "l" + coords([dx * 0.023, dy * 0.034]),
                        "none",
                        INK,
                        number(spots.uniform(0.65, 2.25)),
                        0.77,
                    )
                )
    return "".join(fragments)


def gradients():
    return """
    <defs>
    <linearGradient id="indigo" x2=".3" y2="1">
    <stop stop-color="#e0ecff"/><stop offset=".25" stop-color="#99b6f2"/>
    <stop offset=".51" stop-color="#5386de"/><stop offset=".78" stop-color="#224ca3"/>
    <stop offset="1" stop-color="#0c2465"/></linearGradient>
    <linearGradient id="daylight" x2="0" y2="1">
    <stop stop-color="#fffef9"/><stop offset=".29" stop-color="#d2e1ff"/>
    <stop offset=".65" stop-color="#7ba2ef"/><stop offset=".97" stop-color="#14398e"/></linearGradient>
    <linearGradient id="fall" x2=".04" y2="1">
    <stop stop-color="#2749a1"/><stop offset=".25" stop-color="#dee6ff"/>
    <stop offset=".49" stop-color="#507ae4"/><stop offset=".87" stop-color="#143591"/>
    <stop offset="1" stop-color="#7ea2ee"/></linearGradient>
    <linearGradient id="stem" x2=".8" y2=".45">
    <stop stop-color="#23478a"/><stop offset=".42" stop-color="#c7dded"/>
    <stop offset=".66" stop-color="#81aadb"/><stop offset="1" stop-color="#245294"/></linearGradient>
    <linearGradient id="ivory" x2=".17" y2="1">
    <stop stop-color="#6c8ad8"/><stop offset=".3" stop-color="#f5f5ff"/>
    <stop offset=".57" stop-color="#fffdf0"/><stop offset="1" stop-color="#9eb0f8"/></linearGradient>
    </defs>"""


# The geometry below follows each organ from its attachment out to its margin.
# fmt: off
def iris():
    pen=Random(1879)
    def wash(rows,n,color,wiggle=1):
        return fan(pen,rows,n,color,wiggle)
    stalk=wash([
        (306,237,343,351,306,434,277,556,.8),
        (312,237,344,354,313,435,284,559,.15),
        (323,237,350,373,310,457,294,559,.7),
    ],13,"stem",.16)
    stalk+=wash([
        (301,474,287,363,238,371,191,300,.1),
        (305,473,293,375,244,363,191,300,.1),
        (308,468,307,380,244,355,191,300,.8),
        (310,451,321,398,280,353,191,300,.1),
    ],19,"stem",0)
    stalk+=wash([
        (300,501,303,441,381,399,396,369,.6),
        (302,500,314,438,385,412,396,369,.35),
        (304,499,320,443,386,408,396,369,.1),
        (311,475,340,438,380,421,396,369,.85),
        (318,473,387,423,390,404,396,369,.4),
    ],30,"stem",0)
    stalk+=wash([
        (270,559,277,453,226,375,152,350,.8),
        (278,559,271,471,243,382,152,350,.2),
        (284,559,287,480,225,386,152,350,.02),
        (288,559,304,451,244,383,152,350,.7),
        (292,559,306,440,241,373,152,350,.55),
    ],28,"stem",0)
    stalk+=wash([
        (291,559,324,493,368,500,387,455,.4),
        (293,557,337,519,388,490,387,455,.8),
        (303,559,335,521,378,524,387,455,.15),
    ],18,"stem",0)
    rear=wash([
        (314,243,252,148,187,113,210,69,.7),
        (314,243,280,163,207,105,224,59,.1),
        (314,243,280,152,220,82,240,63,.05),
        (314,243,277,129,258,88,251,55,.3),
        (314,243,302,162,244,82,280,66,.7),
        (321,243,299,163,280,70,292,88,.5),
        (328,242,332,163,292,143,308,100,.9),
    ],76,"indigo",1.6)
    rear+=wash([
        (313,246,238,203,200,177,172,153,.7),
        (314,241,210,160,175,180,173,140,.55),
        (314,241,254,171,182,182,171,129,.18),
        (314,241,271,165,165,149,191,125,.2),
        (314,241,263,176,185,123,196,112,.04),
        (314,241,264,162,201,130,233,124,.47),
        (314,241,284,191,212,110,254,109,.8),
        (314,241,293,191,253,124,267,117,.2),
        (318,239,322,170,257,139,290,134,.5),
    ],82,"daylight",1.5)
    rear+=wash([
        (321,239,356,137,458,175,491,115,.46),
        (321,239,380,140,468,164,477,106,.8),
        (321,239,389,125,441,144,462,93,.16),
        (321,239,379,124,455,137,469,80,.2),
        (321,239,378,104,451,127,434,77,.04),
        (321,239,367,135,433,122,420,65,.28),
        (321,239,375,108,424,124,409,82,.6),
        (321,239,338,103,431,101,389,88,.9),
        (321,239,347,138,385,135,375,105,.2),
        (321,239,342,141,363,122,348,111,.75),
    ],105,"indigo",1.7)
    crown=wash([
        (322,241,334,124,391,123,376,59,.9),
        (322,241,291,147,400,85,370,45,.55),
        (322,241,278,127,396,88,357,42,.18),
        (322,241,267,138,365,81,357,24,.14),
        (322,241,288,138,347,84,342,28,.04),
        (322,241,269,122,342,87,317,17,.15),
        (322,241,283,120,338,95,304,27,.65),
        (322,241,255,135,346,90,289,28,.54),
        (322,241,261,109,302,82,277,40,.06),
        (322,241,243,152,321,72,270,45,.5),
        (322,241,244,141,305,88,261,70,.92),
        (322,241,232,141,304,81,265,82,.35),
        (322,241,235,142,285,96,266,106,.8),
    ],114,"daylight",1.65)
    crown+=wash([
        (324,241,297,148,395,129,376,64,.6),
        (324,241,303,154,398,127,381,71,.25),
        (324,241,316,161,385,130,380,97,.12),
        (324,241,348,182,402,118,377,119,.65),
        (324,241,357,172,394,152,371,146,.9),
    ],40,"indigo",.6)
    left=wash([
        (317,230,196,140,117,165,76,245,.44),
        (317,230,219,163,119,173,75,245,.07),
        (317,230,174,166,145,207,82,251,.3),
        (317,230,196,162,123,207,75,277,.58),
        (317,230,206,156,148,229,68,287,.85),
        (317,230,192,184,168,244,98,284,.33),
        (317,230,195,183,180,257,112,298,.03),
        (317,230,207,184,190,251,122,287,.58),
        (317,230,208,183,164,285,143,285,.7),
        (317,230,178,188,194,260,159,277,.2),
        (317,230,190,205,216,258,179,275,.5),
        (317,230,200,219,215,265,191,257,.84),
        (319,241,210,225,242,260,201,256,.8),
    ],98,"fall",1.6)
    left+=wash([
        (316,234,263,165,164,195,128,208,.5),
        (316,234,263,150,175,186,143,211,.1),
        (316,234,242,157,179,191,150,217,.1),
        (316,234,255,180,180,172,175,213,.66),
        (316,234,234,187,180,197,190,216,.85),
        (316,234,259,200,194,197,207,217,.25),
        (316,239,252,207,218,213,216,218,.12),
    ],50,"ivory",1)
    right=wash([
        (321,225,407,111,523,162,592,211,.62),
        (321,225,423,135,498,156,572,208,.46),
        (321,225,454,137,527,171,593,210,.01),
        (321,225,460,137,542,177,586,228,.3),
        (321,225,476,151,491,174,598,246,.77),
        (321,225,473,137,517,194,578,248,.63),
        (321,225,493,119,492,206,565,267,.15),
        (321,225,480,129,496,217,540,259,.25),
        (321,225,483,123,489,236,531,275,.61),
        (321,225,468,132,490,234,517,274,.96),
        (321,225,441,128,500,246,494,277,.72),
        (321,225,451,144,470,287,478,271,.12),
        (321,225,432,153,481,273,461,260,.67),
        (321,225,408,177,482,264,433,257,.91),
        (321,245,443,182,423,239,427,238,.72),
    ],123,"fall",1.8)
    right+=wash([
        (318,234,390,148,497,151,543,210,.7),
        (318,234,390,155,461,144,523,214,.14),
        (318,234,419,147,487,169,507,202,.01),
        (318,234,394,159,480,173,483,209,.75),
        (318,234,399,164,466,177,469,201,.55),
        (318,234,430,179,444,188,438,215,.04),
        (318,242,397,193,433,198,427,220,.8),
    ],59,"ivory",.68)
# Style branches over the outer segments.
    tuck=wash([
        (319,249,300,185,249,159,218,169,.5),
        (319,249,278,187,236,156,220,184,.05),
        (319,249,282,182,230,171,224,190,.18),
        (319,249,299,185,233,185,248,197,.82),
        (319,249,294,193,262,197,248,201,.1),
    ],29,"daylight",.63)
    tuck+=wash([
        (318,240,339,192,377,134,425,151,.75),
        (318,240,361,171,407,129,429,154,.16),
        (318,240,361,169,414,137,423,167,.07),
        (318,240,364,174,410,145,401,172,.7),
        (318,240,371,178,409,176,399,184,.1),
    ],32,"daylight",.85)
    face=wash([
        (321,209,215,221,248,307,200,306,.65),
        (321,209,232,239,245,290,206,310,.43),
        (321,209,238,254,224,285,204,327,.1),
        (321,209,253,242,217,295,218,350,.19),
        (321,209,271,217,229,350,239,345,.92),
        (321,209,265,220,240,351,249,373,.76),
        (321,209,280,228,237,374,269,368,.05),
        (321,209,279,238,266,386,278,394,.39),
        (321,209,279,203,291,374,299,382,.89),
        (321,209,294,212,310,372,324,382,.16),
        (321,209,297,217,320,365,335,372,.1),
        (321,209,287,227,347,324,348,369,.42),
        (321,209,286,212,372,354,376,352,.84),
        (321,209,312,201,364,335,393,344,.25),
        (321,209,325,231,377,268,412,308,.1),
        (321,209,345,217,370,274,404,282,.76),
        (321,209,379,215,366,270,395,261,.9),
    ],163,"fall",1.93)
    face+=wash([
        (317,209,248,216,272,272,245,303,.75),
        (317,209,267,220,264,262,267,285,.35),
        (317,209,260,218,279,271,277,306,.1),
        (317,209,272,224,299,272,294,295,.08),
        (317,209,283,231,305,291,316,310,.01),
        (317,209,285,211,338,298,350,301,.06),
        (317,209,289,228,340,274,345,262,.48),
        (317,209,319,218,344,256,363,262,.65),
    ],77,"ivory",2.4)
    for i in range(30):
        x=pen.uniform(249,355)
        h=pen.uniform(8,39)
        y=pen.uniform(282,323)-abs(x-298)*.55
        dx=(298-x)*.31
        face+=path("M"+coords([x,y])+"q"+coords([dx*.55,-h*.67,dx,-h]),"none",INK,number(pen.uniform(.45,1.22)),.83)
    for i in range(169):
        t=pen.random()
        x,y=bezier([319,211,297,220,294,245,300,287],t)
        x+=pen.uniform(-1,1)*(2+11*sin(pi*t))
        h=(1-t)*6+pen.random()*6
        face+=path("M"+coords([x,y])+"l"+coords([pen.uniform(-4,4),-h]),"none",pen.choice(["#c57416","#ffb52c","#fed454","#ffed93","#d08a1b"]),1.85)
    face+=wash([
        (321,221,278,207,290,179,272,150,.62),
        (321,221,279,203,300,167,281,162,.07),
        (321,221,289,205,308,163,310,170,.01),
        (321,221,304,205,312,171,322,181,.66),
        (321,221,336,194,327,167,341,163,.2),
        (321,221,362,193,333,152,361,149,.95),
    ],48,"daylight",1.8)
    return "".join(f'<g class="organ {name}">{shape}</g>' for name,shape in (
        ("stalk",stalk),("rear",rear),("crown",crown),("left",left),("right",right),
        ("tuck",tuck),("face",face)))
# fmt: on


def dial():
    """Compass ticks behind the plant are a framing device, not a unit scale."""
    ticks = []
    for i in range(180):
        t = i * pi / 90
        u, v = cos(t), sin(t)
        if 0.46 < t < 1.29:
            continue
        r = 235
        length = 10 if i % 15 == 0 else 5 if i % 5 == 0 else 2.1
        ticks.append(
            "M" + coords((327 + r * u, 264 + r * v)) + "l" + coords((length * u, length * v))
        )
    return f"""<g class="dial" fill="none" stroke="#849cca" stroke-width=".75">
    <path class="orbit" d="M390 483A228 228 0 1 1 531 366" pathLength="1"/>
    <path class="ticks" d="{"".join(ticks)}"/>
    <path stroke-dasharray="2 6" d="M327 2V530M47 264H633"/>
    <path class="crosses" d="M70 143h14m-7 -7v14M548 98h14m-7 -7v14M96 390h14m-7 -7v14"/>
    </g>"""


def scatter():
    """Use a single mark per unique length pair. A tooltip reports all record IDs."""
    key = Path(__file__).resolve().parents[1] / "examples/scientific-plotting/iris/iris.csv"
    points = {}
    with key.open(encoding="ascii", newline="") as f:
        for row in csv.DictReader(f):
            pair = (
                round(10 * float(row["petal_length_cm"])),
                round(10 * float(row["sepal_length_cm"])),
            )
            points.setdefault(pair, []).append(row["id"])
    if (
        len(points) != 123
        or points.get((49, 63)) != ["073", "124"]
        or sum(map(len, points.values())) != 150
    ):
        raise ValueError("Review the iris measurements and the landing page caption.")
    dots = []
    for (pl, sl), ids in sorted(points.items()):
        x, y = 454 + 3.1 * (pl - 8), 506 - 2.7 * (sl - 40)
        marks = ", ".join(ids)
        dots.append(
            f'<circle class="flower-point" cx="{number(x)}" cy="{number(y)}" r="2.1" style="--i:{(pl - 10) * 5 + (13 * sl) % 111}" data-ids="{" ".join(ids)}"><title>{marks} · Petal {pl / 10:.1f} cm · Sepal {sl / 10:.1f} cm</title></circle>'
        )
    ticks = []
    for i in (1, 3, 5, 7):
        x = number(454 + 3.1 * (10 * i - 8))
        ticks.append(f'<path d="M{x} 506v4"/><text x="{x}" y="524">{i}</text>')
    for i in (4, 6, 8):
        y = 506 - 27 * (i - 4)
        ticks.append(f'<path d="M454 {y}h-4"/><text x="440" y="{y + 4}">{i}</text>')
    return f"""<g class="mini" text-anchor="middle" transform="translate(10 0)">
    <g class="scales" fill="none" stroke="currentColor" stroke-width="1">
    <path d="M454 392V506H650"/>{"".join(ticks)}
    </g>
    <g class="axis"><text x="552" y="546">Petal length (cm)</text>
    <text transform="translate(418 449) rotate(-90)">Sepal length (cm)</text></g>
    <g fill="currentColor">{"".join(dots)}</g>
    <circle class="tie" fill="none" stroke="#bf5a1f" stroke-width="1.65" r="7.2" cx="581.1" cy="443.9"/>
    </g>"""


def annotation(name, x, y, d, tx, ty):
    return f"""<g class="leader"><path d="{d}" pathLength="1"/>
    <circle cx="{x}" cy="{y}" r="4.5"/>
    <text x="{tx}" y="{ty}">{name}</text></g>"""


def plate():
    return f"""<svg class="plate" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="iris-title iris-desc" viewBox="0 0 680 578" width="680" height="578" stroke-linecap="round" stroke-linejoin="round">
    <title id="iris-title">Iris anatomy and flower measurements</title>
    <desc id="iris-desc">The petal stands upright and the sepal spreads outwards. This schematic is not to scale. The chart shows 150 UCI iris records at 123 distinct length pairs. The ring marks the position shared by flowers 073 and 124.</desc>
    {gradients().strip()}
    <g id="iris-engraving">{dial()}
    <g class="specimen">{iris()}</g>
    {annotation("Petal", 227, 140, "M227 140L172 85H91", 90, 74)}
    {annotation("Sepal", 506, 238, "M506 238L570 302H656", 577, 292)}
    {scatter()}</g>
    </svg>"""
