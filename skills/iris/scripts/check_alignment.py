#!/usr/bin/env python3
"""Check known vertical axis spines in a final vector PDF at its native size."""

import argparse
import json
import math
from itertools import pairwise
from pathlib import Path

import pymupdf

PT = 72 / 25.4


def audit(page, *, near_x, count, radius=2, min_length=5, tolerance=0.1):
    """Limit the search to a declared band. Extra strokes are ambiguous, never a pass."""
    if (
        not all(math.isfinite(x) for x in (near_x, radius, min_length, tolerance))
        or not 0 <= tolerance < radius
        or min_length <= 0
        or count < 2
    ):
        raise ValueError(
            "Specify two or more spines, positive lengths and a suitable search radius."
        )
    axes = []
    for stroke in page.get_cdrawings():
        if stroke["type"] != "s":
            continue
        for segment in stroke["items"]:
            if segment[0] != "l":
                continue
            (_, (x, y), (u, v)) = segment
            if abs(u - x) > 0.003 or abs(v - y) < min_length * PT or abs(x / PT - near_x) > radius:
                continue
            axes.append((min(y, v) / PT, max(y, v) / PT, x / PT))
    if len(axes) != count:
        raise ValueError(
            f"Found {len(axes)} possible spines, expected {count}. Check the search band."
        )
    axes.sort()
    if any(a[1] > b[0] + 0.01 for a, b in pairwise(axes)):
        raise ValueError("Overlapping candidate spines. Narrow the search band.")
    xs = [a[2] for a in axes]
    spread = max(xs) - min(xs)
    if spread > tolerance + 1e-5:
        raise ValueError(f"Spines differ by {spread:.3f} mm, above {tolerance:g} mm.")
    return {"spines_x_mm": [round(x, 5) for x in xs], "spread_mm": round(spread, 5)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--near-x-mm", required=True, type=float)
    parser.add_argument("--count", required=True, type=int)
    parser.add_argument("--radius-mm", type=float, default=2)
    parser.add_argument("--min-length-mm", type=float, default=5)
    parser.add_argument("--tolerance-mm", type=float, default=0.1)
    args = parser.parse_args()
    try:
        with pymupdf.open(args.pdf) as doc:
            if not doc.is_pdf or not 1 <= args.page <= len(doc):
                raise ValueError("Use a PDF and a valid one-based page number.")
            print(
                json.dumps(
                    audit(
                        doc[args.page - 1],
                        near_x=args.near_x_mm,
                        count=args.count,
                        radius=args.radius_mm,
                        min_length=args.min_length_mm,
                        tolerance=args.tolerance_mm,
                    )
                )
            )
    except (OSError, ValueError, RuntimeError) as err:
        parser.error(str(err))
