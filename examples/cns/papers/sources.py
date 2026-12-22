"""Rebuild the attributed panel excerpts and three extracts from pinned PMC copies."""

import argparse
import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

import openpyxl
import pymupdf

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
# PMC article version, one-based PDF page, panel bounds in points, source SHA-256.
PAPERS = {
    "cell": (
        "PMC13456413.1",
        91,
        (402.4, 60, 586, 212),
        "4cf329b410c285251c9e5bae125501288d046f01ddca28a89d942b2e35373016",
    ),
    "nature": (
        "PMC13645648.1",
        2,
        (197, 104, 330.4, 210),
        "9db59ec317ba5505c37b0db9547fac47abef19d05498e1bdfff6f055f8d0cc98",
    ),
    "science": (
        "PMC12330220.1",
        25,
        (205, 220, 336, 289),
        "8de24efd895ed29b99588cb36328a600013e8f6b33782e14767415f88266da7b",
    ),
}
SUPPLEMENTS = {
    "nature": (
        "41586_2026_11031_MOESM10_ESM.xlsx",
        "4d6c911e45ca8e4f2def1e0537f4384d93b79d525ed73b8e3e34b62aa5c08a50",
    ),
    "science": (
        "NIHMS2101571-supplement-Data_S7.csv",
        "5a7cba9e8bebdc06064e10add9c6804300bb9b0815ab6b9292e444bf2d6ea5ff",
    ),
}


def source(journal, file, digest, cache):
    if cache:
        content = (cache / file).read_bytes()
    else:
        with urlopen(BASE + PAPERS[journal][0] + "/" + file, timeout=90) as response:
            content = response.read()
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError(f"Source has changed. Check {file} before using it.")
    return content


def cell():
    # Manual transcription of all numerical bar labels in Hansen et al., Fig. 3C.
    yield ["Assembly", "Year", "Ins", "Del"]
    yield ["Ash1v2", 2020, "20.1", "14.9"]
    yield ["Hifiasm", 2021, "8.3", "3.2"]
    yield ["HPRCv1", 2022, "3.9", "1.8"]
    yield ["Verkko v1", 2023, "9.2", "4.7"]
    yield ["ONT/LC24", 2024, "2.4", "3.5"]


def nature(content):
    # Retain worksheet coordinates rather than implying IDs link separate groups.
    yield ["sheet", "cell", "sex", "larval_yeast_pct", "weight_ug"]
    book = openpyxl.load_workbook(io.BytesIO(content), data_only=True)
    for sheet, sex in [("Fig.1d", "Female"), ("Fig.1e", "Male")]:
        table = book[sheet]
        for col, percentage in enumerate([8, 2, 1], 1):
            assert table.cell(2, col).value == f"{percentage}%"
            for row in range(3, 33):
                item = table.cell(row, col)
                assert isinstance(item.value, int)
                yield [sheet, item.coordinate, sex, percentage, item.value]


def science(content):
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    series = reader.fieldnames[3:14]
    yield ["row_id", "pre", "post", *series, "conserved", "specific_adj"]
    for r in reader:
        assert sum(float(r[s]) > 0 for s in series) == int(r["conserved"])
        yield [
            r[""],
            r["pre"],
            r["post"],
            *[r[s] for s in series],
            r["conserved"],
            r["specific_adj"],
        ]


def build(dest, cache=None):
    dest.mkdir(parents=True, exist_ok=False)
    for journal, (pmc, page, rect, digest) in PAPERS.items():
        raw = source(journal, pmc + ".pdf", digest, cache)
        # Render only the requested PDF viewport. Preserve every mark, label and colour.
        with pymupdf.open(stream=raw, filetype="pdf") as doc:
            doc[page - 1].get_pixmap(
                clip=pymupdf.Rect(rect), dpi=576 if journal == "nature" else 300
            ).save(dest / f"{journal}-original.png")
        rows = (
            cell()
            if journal == "cell"
            else {"nature": nature, "science": science}[journal](
                source(journal, *SUPPLEMENTS[journal], cache)
            )
        )
        with (dest / f"{journal}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as stream:
            csv.writer(stream, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--cache", type=Path, help="Directory of original PMC filenames for offline use"
    )
    args = parser.parse_args()
    build(args.destination, args.cache)
