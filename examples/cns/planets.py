"""Adapt Agol et al. (2021), Tables 5 and 6, doi:10.3847/PSJ/abd022 (CC BY 4.0)."""

import csv
import sys
from decimal import Decimal
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "published-studies/data/transit.csv"


def convert(source, dest):
    """Keep the original precision when converting asymmetric errors to bounds."""
    table = csv.writer(dest, lineterminator="\n")
    table.writerow(["Planet", "Duration", "Density", "Lower", "Upper"])
    for row in csv.DictReader(source):
        density = Decimal(row["rho_earth"])
        lo = density - Decimal(row["rho_minus"])
        hi = density + Decimal(row["rho_plus"])
        table.writerow([row["planet"], row["duration_min"], density, lo, hi])


if __name__ == "__main__":
    with SOURCE.open(encoding="utf-8", newline="") as raw:
        convert(raw, sys.stdout)
