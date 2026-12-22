"""Recover discrete values from a saved PDF and compare with its source records."""

import argparse
import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

import pymupdf

MM = 72 / 25.4


def check(valid, message):
    if not valid:
        raise ValueError(message)


def tick_scale(axis, paths, words):
    """Use stroke centres for sub-point placement, with units from printed text."""
    y = axis["axis_mm"]
    labels = []
    for obj in paths:
        if obj["type"] != "s":
            continue
        a, b, c, d = [v / MM for v in obj["rect"]]
        if (
            abs(a - c) > 0.002
            or abs(b - y) > 0.002
            or abs(d - b - 1) > 0.002
            or not axis["left_mm"] - 0.01 <= a <= axis["right_mm"] + 0.01
        ):
            continue
        matches = [
            word
            for x0, y0, x1, y1, word, *_ in words
            if abs((x0 + x1) / (2 * MM) - a) < 0.35
            and abs((y0 + y1) / (2 * MM) - y - 3.45) < 0.7
        ]
        check(len(matches) == 1, "Cannot associate a printed tick with a label.")
        labels.append((a, float(matches[0].replace("−", "-"))))
    labels.sort()
    check(len(labels) >= 2, "At least two labelled ticks are required.")
    left, low = labels[0]
    right, high = labels[-1]
    check(right > left and high > low, "Invalid printed axis.")
    slope = (high - low) / (right - left)
    for x, v in labels:
        check(
            abs((v - low) / slope - (x - left)) < 0.004,
            "Inconsistent printed tick scale.",
        )
    return lambda v: left + (v - low) / slope


def check_pdf(pdf, axes, cfg, rows, marks):
    spec = cfg["paired_profile"]
    expected = {}
    for row in rows:
        key = row[cfg["id"]]
        group = row[spec["group"]]
        values = [
            None if row[f] in ("", "NA") else Decimal(row[f]) for f in spec["fields"]
        ]
        if None not in values:
            values.append(values[0] - values[1])
        for j, v in enumerate(values):
            if v is not None:
                check((key, j) not in expected, "Repeated source identity.")
                expected[key, j] = (group, float(v))
    with pymupdf.open(pdf) as doc:
        paths = doc[0].get_cdrawings()
        words = doc[0].get_text("words")
    ticks = [tick_scale(a, paths, words) for a in axes]
    # Locate the actual exported rectangles, including any accidental extras.
    cells = []
    for obj in paths:
        if obj["type"] != "f" or obj["items"][0][0] != "re":
            continue
        a, b, c, d = [v / MM for v in obj["rect"]]
        if abs(a) < 0.001 and abs(b) < 0.001:  # page background
            continue
        x, y = (a + c) / 2, (b + d) / 2
        for panel, axis in enumerate(axes):
            if not axis["left_mm"] - 0.01 <= x <= axis["right_mm"] + 0.01:
                continue
            for band in axis["rows"]:
                if not band["top_mm"] <= y < band["bottom_mm"]:
                    continue
                side = 2 if panel else int(y < band["base_mm"])
                size = axis["tile_mm"]
                check(
                    max(abs(c - a - size), abs(d - b - size)) < 0.004,
                    f"Unexpected tile size {a, b, c, d}.",
                )
                cells.append((x, y, side, band["group"]))
    total = len(expected)
    check(
        len(cells) == len(marks) == total, "Missing or extra PDF tiles or mark links."
    )
    errors = []
    for mark in marks:
        j = mark["series"]
        pair = expected.pop((mark["key"], j), None)
        check(
            pair == (mark["group"], mark["value"]),
            "A linked value differs from the input.",
        )
        matches = [
            p
            for p in cells
            if abs(p[0] - mark["x_mm"]) < 0.004 and abs(p[1] - mark["y_mm"]) < 0.004
        ]
        check(len(matches) == 1, "A tile moved, vanished or overlaps another tile.")
        x, y, side, group = matches[0]
        cells.remove(matches[0])
        check(
            j == side and group == mark["group"],
            "A tile crossed its baseline or group boundary.",
        )
        errors.append(abs(ticks[int(j == 2)](pair[1]) - x))
    check(
        not expected and max(errors) < 0.005,
        "Plotted value differs from the printed tick scale.",
    )
    n = Counter(m["series"] for m in marks)
    return {
        "tiles": total,
        "raw_measurements": n[0] + n[1],
        "differences": n[2],
        "max_horizontal_error_mm": round(max(errors), 6),
    }


def audit(path):
    def read(name):
        return json.loads((path / name).read_text(encoding="utf-8"))

    with (path / "records.csv").open(encoding="utf-8", newline="") as source:
        return check_pdf(
            path / "figure.pdf",
            read("axes.json"),
            read("recipe.json"),
            list(csv.DictReader(source)),
            read("marks.json"),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(json.dumps(audit(parser.parse_args().folder), indent=2))
