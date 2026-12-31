#!/usr/bin/env python3
"""Generate the example data: points on the line y = 2x + 1 with three levels of noise.

    python3 code/generate_synthetic_data.py

Writes data/synthetic.csv. The seed is fixed, so every run gives the same file.
"""

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "synthetic.csv"

SEED = 42
SLOPE, INTERCEPT = 2.0, 1.0
NOISE_LEVELS = [0.5, 1.0, 2.0]  # standard deviation of the noise
RUNS = 100  # datasets per noise level
POINTS = 20  # points per dataset, x between 0 and 10


def main() -> None:
    rng = random.Random(SEED)
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["noise", "run", "x", "y"])
        for noise in NOISE_LEVELS:
            for run in range(RUNS):
                for _ in range(POINTS):
                    x = rng.uniform(0, 10)
                    y = SLOPE * x + INTERCEPT + rng.gauss(0, noise)
                    writer.writerow([noise, run, f"{x:.6f}", f"{y:.6f}"])
    print(f"written: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
