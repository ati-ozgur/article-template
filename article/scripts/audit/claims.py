"""Everything this article says about its data. See "Checking numbers against the data" in README.md.

Write the text AROUND the number in a pattern, not the number itself: a copy with an old value is
then found and reported. Curly quotes in the article are plain ' and " here, and spaces and line
breaks are single spaces. Functions belong in sources.py.
"""

from registry import O, S, en, tr  # noqa: F401
from sources import *  # noqa: F401,F403

# Numbers that are part of the design, not results: S and O are not needed for them.
CONSTANTS: list[float] = [100, 20]  # datasets per noise level, points per dataset

# Files in data/ that the number scan compares with. List only files with results: a large file
# with raw data contains nearly every number, and then everything "looks like data".
RESULT_FILES: list[str] = ["*.json", "*.csv", "*.txt"]

# Sections (number or title) where years such as 1998 are not reported by the number scan.
HISTORY_SECTIONS: list[str] = []

# Sections in another language than `lang` in _quarto.yml, e.g. {"Abstract": "en"}.
SECTION_LANGUAGES: dict[str, str] = {}

# ---------------------------------------------------------------- 4 Experimental results
# Claims of the example results. Replace them with your own.
S("K01", "Median slope error at the three noise levels", "slope-errors.csv", slope_medians,
  [r"median slope error is " + en.D + ", " + en.D + " and " + en.D
   + " at noise levels of " + en.D + ", " + en.D + " and " + en.D])

S("K02", "Table of slope errors", "slope-errors.csv", slope_errors,
  [r"\| " + en.D + r" \| " + en.D + r" \| " + en.D + r" \|"],
  at_least=3, by_row=True)

O("P01", "The error grows with the noise", "slope-errors.csv",
  lambda: (slope_medians()[:3] == sorted(slope_medians()[:3]), f"medians {slope_medians()[:3]}"),
  [r"error increases with the noise"])
