"""Tools for sources.py and claims.py: reading data files, number patterns, S() and O()."""

import csv
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Callable, Iterable

DATA = Path(__file__).resolve().parents[2] / "data"


# --------------------------------------------------------------------- numbers in the article
class Language:
    """How numbers are written, and pattern pieces for them (each piece is one regex group).

    D   12,5      number
    SD  −7,3      number that may have a sign
    B   12 765    whole number that may have thousands separators
    """

    def __init__(self, decimal: str, thousands: str) -> None:
        dec, sep = re.escape(decimal), f"[{re.escape(thousands)} ]"
        self.decimal, self.thousands = decimal, thousands
        grouped = rf"\d{{1,3}}(?:{sep}\d{{3}})+(?!\d)"
        power = r"(?: ?(?:\\times|×) ?10\^\{?[-−]?\d+\}?)"
        self._grouped = re.compile(rf"{grouped}(?:{dec}\d+)?")
        self.D = rf"(\d+(?:{dec}\d+)?)"
        self.SD = rf"([-−+]?\d+(?:{dec}\d+)?)"
        self.B = rf"({grouped}|\d+)"
        self.ANY = re.compile(
            rf"(?<![\w.,{{^])(?<![^\W\d_]-)"  # not inside a word, a number or an exponent
            rf"((?:(?<!\d)[-−])?(?:10\^\{{?[-−]?\d+\}}?|(?:{grouped}|\d+)(?:{dec}\d+)?{power}?))(?!\d)")

    def parse(self, text: str) -> tuple[float, float]:
        """Value and rounding tolerance (half a unit of the last printed digit)."""
        text = text.replace("−", "-").replace("\\times", "×").strip()
        if power := re.fullmatch(r"(-?)10\^\{?(-?\d+)\}?", text):
            value = 10.0 ** int(power.group(2))
            return (-value if power.group(1) else value), value * 0.05
        exponent = 0
        if scaled := re.fullmatch(r"(.+?) ?× ?10\^\{?(-?\d+)\}?", text):
            text, exponent = scaled.group(1), int(scaled.group(2))
        if self._grouped.fullmatch(text.lstrip("+-")):
            text = text.replace(self.thousands, "")
        text = text.replace(" ", "").replace(self.decimal, ".")
        decimals = len(text.split(".")[1]) if "." in text else 0
        return float(text) * 10.0 ** exponent, 0.5 * 10.0 ** (exponent - decimals)


tr = Language(decimal=",", thousands=".")
en = Language(decimal=".", thousands=",")
LANGUAGES = {"tr": tr, "en": en}


# --------------------------------------------------------------------------------- data files
F = r"([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)"  # a number in a data file


@lru_cache(maxsize=None)
def data(name: str) -> str:
    """Text of data/<name>."""
    try:
        return (DATA / name).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise LookupError(f"data/{name} does not exist") from None


def J(name: str, path: str):
    """Value in a JSON file: J("results.json", "ga.median.0") -> data["ga"]["median"][0]."""
    value = json.loads(data(name))
    for key in path.split("."):
        try:
            value = value[int(key)] if isinstance(value, list) else value[key]
        except (KeyError, IndexError, ValueError, TypeError):
            raise LookupError(f"data/{name}: no value at '{path}' (stopped at '{key}')") from None
    return value


def C(name: str, column: str, **where: str) -> list[float]:
    """Column of a CSV file, for the rows that match: C("table1.csv", "median", method="GA")."""
    rows = list(csv.DictReader(data(name).splitlines()))
    if not rows or not {column, *where} <= rows[0].keys():
        raise LookupError(f"data/{name}: no column {sorted({column, *where} - (rows[0].keys() if rows else set()))}")
    values = [float(r[column]) for r in rows if all(r[k] == str(v) for k, v in where.items())]
    if not values:
        raise LookupError(f"data/{name}: no row with {where}")
    return values


def V(name: str, pattern: str) -> list[float]:
    """Groups of the first match of a regex in a text file."""
    return VA(name, pattern)[0]


def VA(name: str, pattern: str) -> list[list[float]]:
    """Groups of every match of a regex in a text file."""
    found = [[float(g) for g in m.groups()] for m in re.finditer(pattern, data(name))]
    if not found:
        raise LookupError(f"data/{name}: pattern not found: {pattern}")
    return found


# ------------------------------------------------------------------------------------- claims
CLAIMS: list[dict] = []


def S(id: str, description: str, file: str, source: Callable[[], list], patterns: Iterable, *,
      at_least: int = 1, tol: float | Callable[[float], float] = 0, by_row: bool = False) -> None:
    """Numeric claim: every number the patterns find must equal the value from the data.

    source    function that returns a list of values (or a list of rows with by_row)
    patterns  regex, or (regex, [i, j, ...]): group k is compared with value [i, j, ...][k];
              (regex, [i, j, ...], "en") if the sentence is in another language
    at_least  fewer matches than this is an error (a copy was reworded or deleted)
    tol       extra tolerance beyond rounding: a number or a function of the value
    by_row    the n-th match of a pattern is compared with row n
    """
    CLAIMS.append(dict(id=id, description=description, file=file, source=source, patterns=list(patterns),
                       at_least=at_least, tol=tol, by_row=by_row))


def O(id: str, description: str, file: str, condition: Callable[[], tuple[bool, str]],
      patterns: Iterable[str]) -> None:
    """Proposition: condition() returns (true or false, explanation); the patterns find the sentence."""
    CLAIMS.append(dict(id=id, description=description, file=file, condition=condition, patterns=list(patterns)))
