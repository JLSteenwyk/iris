"""Compare three recurring identities on an actual background at the intended mark size."""

import argparse
from itertools import combinations
from pathlib import Path

import figures as fg
import numpy as np
from canvas import Canvas, Style, palette, positive, require
from colorspacious.cvd import machado_et_al_2009_matrix
from matplotlib.colors import to_hex, to_rgb, to_rgba

VIEWS = ("original", "gray", "protanomaly", "deuteranomaly", "tritanomaly")
SIZES = {"point": 2.5, "line": 0.65, "fill": 12, "text": 8}
CANDIDATES = (
    "contrast_three",
    "deep_three",
    "ink_pine_teal",
    "muted_nine",
    "ito_seven",
)


def linear(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def luminance(x):
    return x @ [0.2126, 0.7152, 0.0722]


def oklab(rgb):
    lms = (
        rgb
        @ np.array(
            [
                [0.4122214708, 0.5363325363, 0.0514459929],
                [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005],
            ]
        ).T
    )
    return (
        np.cbrt(lms)
        @ np.array(
            [
                [0.2104542553, 0.7936177850, -0.0040720468],
                [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660],
            ]
        ).T
    )


def views(srgb):
    """Model solid sRGB patches. Round the simulated proof to displayable 8-bit colors."""
    x = linear(srgb)
    for mode in VIEWS:
        if mode == "original":
            sim = x
        elif mode == "gray":
            sim = np.repeat(luminance(x)[:, None], 3, axis=1)
        else:
            sim = np.clip(x @ machado_et_al_2009_matrix(mode, 100).T, 0, 1)
        encoded = np.where(sim <= 0.0031308, 12.92 * sim, 1.055 * sim ** (1 / 2.4) - 0.055)
        yield mode, np.rint(encoded * 255) / 255


def screen(colors, background, alpha):
    require(to_rgba(background)[3] == 1, "Choose an opaque background.")
    bg = np.array(to_rgb(background))
    ink = np.array([to_rgb(c) for c in colors])
    result = {}
    for mode, rgb in views(np.vstack([alpha * ink + (1 - alpha) * bg, bg])):
        x = linear(rgb)
        y = luminance(x) + 0.05
        labs = oklab(x[:-1])
        result[mode] = {
            "patches": [to_hex(c) for c in rgb],
            "ratios": np.maximum(y[:-1] / y[-1], y[-1] / y[:-1]).tolist(),
            "gap": 100 * min(np.linalg.norm(a - b) for a, b in combinations(labs, 2)),
        }
    return result


def compare(use="point", size=None, background="#ffffff", alpha=1, locked=None):
    require(use in SIZES, "Choose point, line, fill or text.")
    size = positive(SIZES[use] if size is None else size, "size in points")
    require(0 < alpha <= 1, "Choose opacity above zero and at most one.")
    require(
        size <= (12 if use == "text" else 18),
        "This proof fits text up to 12 pt or graphics up to 18 pt.",
    )
    minimum = 4.5 if use == "text" else 3
    results = {}
    for name in dict.fromkeys([*CANDIDATES, *([locked] if locked else [])]):
        colors = palette(name)[:3]
        proof = screen(colors, background, alpha)
        results[name] = {
            "colors": colors,
            "views": proof,
            "minimum_ratio": min(min(d["ratios"]) for d in proof.values()),
            "minimum_gap": min(d["gap"] for d in proof.values()),
        }
    # Protect a manuscript choice. For new work keep familiar roles when viable.
    eligible = [k for k, v in results.items() if v["minimum_ratio"] >= minimum]
    fine = (use == "line" and size <= 1.2) or (use in ("point", "fill") and size <= 4)
    preference = "deep_three" if fine else "contrast_three"
    pick = locked or (
        preference
        if preference in eligible
        else max(eligible, key=lambda k: results[k]["minimum_gap"], default=None)
    )
    return {
        "use": use,
        "size_pt": size,
        "background": to_hex(background),
        "alpha": alpha,
        "minimum": minimum,
        "locked": locked,
        "choice": pick,
        "review": pick not in eligible,
        "candidates": results,
    }


def build(out, report):
    fg.as_json(out / "colors.json", report)
    style = Style("general", 183, {"font": "DejaVu Sans"})
    choices = report["candidates"]
    p = Canvas(style, 29 + len(choices) * 21)
    p.text(
        3,
        4,
        f"{report['use'].title()} proof at {report['size_pt']:g} pt",
        bold=True,
        align="left",
    )
    p.text(
        180,
        4,
        f"Background {report['background']}    Opacity {report['alpha']:g}",
        align="right",
    )
    for j, title in enumerate(("Original", "Gray", "Protan", "Deutan", "Tritan")):
        p.text(52 + j * 27.8, 11, title)
    for i, (name, score) in enumerate(choices.items()):
        y = 23 + i * 21
        p.text(3, y - 2, name, 7, align="left", bold=report["choice"] == name)
        p.text(3, y + 3, f"Min. {score['minimum_ratio']:.2f} to 1", 7, align="left")
        for j, v in enumerate(score["views"].values()):
            x = 52 + j * 27.8
            colors = v["patches"]
            p.box(x - 13, y - 8, 26, 16, colors[-1])
            for k, c in enumerate(colors[:3]):
                u = x + (k - 1) * 8.1
                width = report["size_pt"]
                if report["use"] == "text":
                    p.text(u, y, "Aa", width, c=c)
                elif report["use"] == "line":
                    p.rule(u - 3, y + 2, u + 3, y - 2, c, width)
                elif report["use"] == "fill":
                    s = width * 25.4 / 72
                    p.box(u - s / 2, y - s / 2, s, s, c)
                else:
                    s = width * 25.4 / 72
                    p.oval(u, y, s, s, c, "none")
    status = (
        "Review contrast or add a boundary" if report["review"] else "Verify on the final artwork"
    )
    p.text(
        3,
        p.h - 5,
        f"{report['choice'] or 'No matching palette'}   /   {status}",
        align="left",
    )
    p.check()
    p.fig.savefig(out / "proof.pdf", metadata={"CreationDate": None})
    fg.plt.close(p.fig)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--use", choices=SIZES, default="point")
    cli.add_argument("--size-pt", type=float)
    cli.add_argument("--background", default="#ffffff")
    cli.add_argument("--alpha", type=float, default=1)
    cli.add_argument(
        "--keep",
        help="Preserve the first three colors of this named palette, even if flagged.",
    )
    cli.add_argument("--out", type=Path, required=True)
    a = cli.parse_args()
    try:
        r = compare(a.use, a.size_pt, a.background, a.alpha, a.keep)
        fg.transaction(a.out, lambda out: build(out, r))
        print(
            "Review contrast." if r["review"] else "Suggested for proofing.",
            r["choice"] or "No qualifying trio.",
        )
    except (ValueError, OSError) as e:
        cli.error(str(e))
