#!/usr/bin/env python3
"""Example experiment: fit a line to each synthetic dataset and measure the error of the slope.

    python3 code/run_experiment.py

Reads data/synthetic.csv and writes the results that the article uses:
    article/data/slope-errors.csv            checked by article/scripts/audit/
    article/tables/_table-slope-errors.qmd   included in the article
"""

import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from generate_synthetic_data import SLOPE

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic.csv"
RESULTS = ROOT / "article" / "data" / "slope-errors.csv"
TABLE = ROOT / "article" / "tables" / "_table-slope-errors.qmd"


def slope_errors() -> dict[float, list[float]]:
    """Absolute error of the fitted slope for every run, by noise level."""
    points = defaultdict(lambda: ([], []))
    with open(DATA, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            xs, ys = points[float(row["noise"]), int(row["run"])]
            xs.append(float(row["x"]))
            ys.append(float(row["y"]))
    errors = defaultdict(list)
    for (noise, _), (xs, ys) in points.items():
        errors[noise].append(abs(statistics.linear_regression(xs, ys).slope - SLOPE))
    return errors


def main() -> None:
    if not DATA.exists():
        sys.exit(f"{DATA.relative_to(ROOT)} not found, run code/generate_synthetic_data.py first")
    rows = [(noise, statistics.median(e), max(e)) for noise, e in sorted(slope_errors().items())]

    RESULTS.parent.mkdir(exist_ok=True)
    with open(RESULTS, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["noise", "median", "max"])
        writer.writerows([noise, f"{median:.6f}", f"{largest:.6f}"] for noise, median, largest in rows)

    lines = ["<!-- Written by code/run_experiment.py, do not edit. -->", "",
             "| Noise level | Median error | Maximum error |", "|---:|---:|---:|"]
    lines += [f"| {noise:.1f} | {median:.3f} | {largest:.3f} |" for noise, median, largest in rows]
    lines += ["", ": Error of the fitted slope {#tbl-slope-errors}", ""]
    TABLE.write_text("\n".join(lines), encoding="utf-8")
    print(f"written: {RESULTS.relative_to(ROOT)}, {TABLE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
