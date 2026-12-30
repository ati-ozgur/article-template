"""Everything this article says about its data. See "Checking numbers against the data" in README.md.

Write the text AROUND the number in a pattern, not the number itself: a copy with an old value is
then found and reported. Curly quotes in the article are plain ' and " here, and spaces and line
breaks are single spaces. Functions belong in sources.py.
"""

from registry import O, S, en, tr  # noqa: F401
from sources import *  # noqa: F401,F403

# Numbers that are part of the design, not results: S and O are not needed for them.
CONSTANTS: list[float] = []

# Files in data/ that the number scan compares with. List only files with results: a large file
# with raw data contains nearly every number, and then everything "looks like data".
RESULT_FILES: list[str] = ["*.json", "*.csv", "*.txt"]

# Sections (number or title) where years such as 1998 are not reported by the number scan.
HISTORY_SECTIONS: list[str] = []

# Sections in another language than `lang` in _quarto.yml, e.g. {"Abstract": "en"}.
SECTION_LANGUAGES: dict[str, str] = {}

# ---------------------------------------------------------------- 4 Experimental results
# S("K01", "Median error at 0.25, 0.5 and 1 degree", "errors.csv", medians,
#   [(r"median error of " + en.D + ", " + en.D + " and " + en.D + " m", [0, 1, 2]),
#    (r"at 1 degree the median is " + en.D + " m", [2])],
#   at_least=3)
#
# O("P01", "The error grows with noise", "errors.csv",
#   lambda: (medians() == sorted(medians()), f"medians {medians()}"),
#   [r"error increases with noise"])
