"""Shared paths and independent, fixed-resolution proof comparisons."""

import json
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / "skills/iris/scripts"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def proof(path):
    with pymupdf.open(path / "figure.pdf") as doc:
        return doc[0].get_pixmap(dpi=180).samples
