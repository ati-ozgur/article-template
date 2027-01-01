#!/usr/bin/env python3
"""Check the numbers in the article against the data files.

    python3 scripts/audit/audit.py                 # render, check, write scripts/audit/out/
    python3 scripts/audit/audit.py --no-write      # only print the result (used on GitHub)
    python3 scripts/audit/audit.py --docx old.docx # check an older Word file, write nothing

Outputs:
    scripts/audit/out/claim_table.md    every claim, its data file, all its places, its status
    scripts/audit/out/number_scan.txt   numbers that no claim covers

Exit code 1 if a claim fails. Numbers without a source are listed but do not fail the audit;
use --strict to fail on them too.
"""

import argparse
import ast
import bisect
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import registry  # noqa: E402
from registry import LANGUAGES  # noqa: E402
from text import ROOT, Text, render  # noqa: E402

OUT = HERE / "out"
DATA_NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?![\w])")
YEAR = re.compile(r"1[6-9]\d\d|20\d\d")


def article_language() -> str:
    found = re.search(r"^lang:\s*[\"']?([a-z]{2})", (ROOT / "_quarto.yml").read_text(encoding="utf-8"), re.M)
    return found.group(1) if found and found.group(1) in LANGUAGES else "en"


# ------------------------------------------------------------------------------------ claims
def registry_errors() -> list[str]:
    """Mistakes that Python accepts silently but that make a claim read the wrong data."""
    def functions(name: str) -> list[str]:
        tree = ast.parse((HERE / name).read_text(encoding="utf-8"))
        return [node.name for node in tree.body if isinstance(node, ast.FunctionDef)]

    def repeated(names: list[str]) -> list[str]:
        return [name for name, count in Counter(names).items() if count > 1]

    errors = []
    if names := repeated(functions("sources.py")):
        errors.append(f"function defined twice in sources.py: {', '.join(names)}")
    if names := functions("claims.py"):
        errors.append(f"function in claims.py, move it to sources.py: {', '.join(names)}")
    if names := repeated([claim["id"] for claim in registry.CLAIMS]):
        errors.append(f"claim id used twice: {', '.join(names)}")
    return errors


def check_numbers(claim: dict, matches: list, language: str, article: Text) -> tuple[list[str], str]:
    source = claim["source"]()
    errors, seen_rows = [], Counter()
    for pattern, indexes, pattern_language, match in matches:
        row = source
        if claim["by_row"]:
            n = seen_rows[pattern]
            seen_rows[pattern] += 1
            if n >= len(source):
                errors.append(f"EXTRA MATCH: {article.place(match.start())}, the data has {len(source)} rows")
                continue
            row = source[n]
        for k, printed in enumerate(match.groups()):
            if printed is None:
                continue
            index = indexes[k] if indexes is not None else k
            expected = float(row[index])
            value, rounding = LANGUAGES[pattern_language or language].parse(printed)
            tol = claim["tol"](expected) if callable(claim["tol"]) else claim["tol"]
            if abs(value - expected) > max(rounding * (1 + 1e-7) + 1e-12, tol):
                offset = match.start(k + 1)
                errors.append(f"MISMATCH: {article.place(offset)} (section {article.section(offset)}) "
                              f"text '{printed}', data {expected:g}")
    if len(matches) < claim["at_least"]:
        errors.append(f"NOT FOUND: {len(matches)} matches in the text, at least {claim['at_least']} expected")
    return errors, ""


def check_proposition(claim: dict, matches: list) -> tuple[list[str], str]:
    errors = [] if matches else ["NOT FOUND: the sentence is not in the text"]
    holds, explanation = claim["condition"]()
    if not holds:
        errors.append(f"FALSE: {explanation}")
    return errors, explanation


def check(claim: dict, article: Text, language: str) -> dict:
    """A mistake in one claim is reported there and does not stop the others."""
    result = {**claim, "matches": [], "note": "", "errors": []}
    try:
        matches = []
        for pattern in claim["patterns"]:
            pattern, indexes, pattern_language = (*((pattern,) if isinstance(pattern, str) else pattern), None, None)[:3]
            matches += [(pattern, indexes, pattern_language, m) for m in re.finditer(pattern, article.text)]
        result["matches"] = [m for *_, m in matches]
        if "condition" in claim:
            result["errors"], result["note"] = check_proposition(claim, matches)
        else:
            result["errors"], result["note"] = check_numbers(claim, matches, language, article)
    except LookupError as error:
        kind = "DATA ERROR" if type(error) is LookupError else "CLAIM ERROR"
        result["errors"].append(f"{kind}: {error if kind == 'DATA ERROR' else repr(error)}")
    except Exception as error:  # noqa: BLE001
        result["errors"].append(f"CLAIM ERROR: {error!r}")
    return result


# -------------------------------------------------------------------------------- number scan
def data_numbers(patterns: list[str]) -> list[float]:
    pool = set()
    for path in {p for pattern in patterns for p in registry.DATA.glob(pattern)}:
        if path.is_file():
            for number in DATA_NUMBER.findall(path.read_text(encoding="utf-8")):
                value = abs(float(number))
                pool |= {value, value * 100, value / 100, value * 1000}  # percentages, units
    return sorted(pool)


def scan(article: Text, results: list[dict], claims, language: str) -> list[tuple[str, str, str, str, str]]:
    """(class, place, section, number, context) of every number that no claim covers."""
    skip = list(article.skip)
    for result in results:
        for match in result["matches"]:
            skip[match.start():match.end()] = [True] * (match.end() - match.start())
    pool = data_numbers(claims.RESULT_FILES)
    constants = {abs(float(c)) for c in claims.CONSTANTS}
    out = []
    for code, lang in LANGUAGES.items():
        for match in lang.ANY.finditer(article.text):
            offset = match.start()
            section = article.section(offset)
            if claims.SECTION_LANGUAGES.get(section, language) != code or skip[offset]:
                continue
            printed = match.group(1)
            if section in claims.HISTORY_SECTIONS and YEAR.fullmatch(printed):
                continue
            value, rounding = lang.parse(printed)
            value, rounding = abs(value), rounding * (1 + 1e-7)
            nearest = bisect.bisect_left(pool, value - rounding)
            if value in constants:
                kind = "constant"
            elif nearest < len(pool) and pool[nearest] <= value + rounding:
                kind = "looks like data"
            else:
                kind = "NO SOURCE"
            context = article.text[max(0, offset - 45):match.end() + 25]
            out.append((offset, kind, article.place(offset), section, printed, context))
    return [row[1:] for row in sorted(out)]


# ------------------------------------------------------------------------------------ outputs
def claim_table(results: list[dict], article: Text) -> str:
    failed = sum(bool(r["errors"]) for r in results)
    lines = [
        "# Claim table", "",
        "Written by `python3 scripts/audit/audit.py`, do not edit.",
        "When a value changes, every place listed for its claim must change.", "",
        f"{len(results)} claims, {failed} with problems.", "",
        "| Id | Claim | Data file | Places in the text | Status |", "|---|---|---|---|---|",
    ]
    for r in results:
        places: dict[str, list[str]] = {}
        for match in r["matches"]:
            offset = match.start(1) if match.re.groups and match.group(1) else match.start()
            places.setdefault(article.section(offset), []).append(article.place(offset))
        where = "; ".join(f"{s} ({', '.join(dict.fromkeys(p))})" for s, p in places.items()) or "—"
        status = f"**{' / '.join(r['errors'])}**" if r["errors"] else "ok" + (f" ({r['note']})" if r["note"] else "")
        cells = [r["id"], r["description"], r["file"], where, status]
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return "\n".join(lines) + "\n"


def scan_report(rows: list[tuple], counts: Counter) -> str:
    lines = [
        "NUMBER SCAN, written by scripts/audit/audit.py: numbers that no claim covers.", "",
        "NO SOURCE        not in any data file: add a claim, add it to CONSTANTS, or fix the text.",
        "looks like data  equals a number in a data file after rounding, perhaps from the wrong row:",
        "                 add a claim if it matters.",
        "constant         listed in CONSTANTS (not shown below).", "",
        "Not covered: " + summary(counts), "",
    ]
    for kind in ("NO SOURCE", "looks like data"):
        lines.append(f"===== {kind} =====")
        lines += [f"{place} [{section}] {number} :: …{context}…"
                  for k, place, section, number, context in rows if k == kind]
        lines.append("")
    return "\n".join(lines)


def summary(counts: Counter) -> str:
    return ", ".join(f"{counts[k]} {k}" for k in ("NO SOURCE", "looks like data", "constant"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the numbers in the article against the data files.")
    parser.add_argument("--docx", type=Path, help="check this Word file instead of the current article")
    parser.add_argument("--method", default="", help="method profiles of the article, e.g. machine-learning,deep-learning")
    parser.add_argument("--no-write", action="store_true", help="do not write scripts/audit/out/")
    parser.add_argument("--strict", action="store_true", help="also fail on numbers without a source")
    options = parser.parse_args()

    import claims

    language = article_language()
    article = Text(options.docx or render(options.method), with_sources=options.docx is None)
    problems = registry_errors()
    results = [check(claim, article, language) for claim in registry.CLAIMS]
    rows = scan(article, results, claims, language)
    counts = Counter(row[0] for row in rows)

    failed = sum(bool(r["errors"]) for r in results)
    print(f"claims: {len(results)}, with problems: {failed}")
    for error in problems:
        print(f"  REGISTRY ERROR: {error}")
    for r in results:
        for error in r["errors"]:
            print(f"  {r['id']}: {error}")
    print(f"numbers not covered by a claim: {summary(counts)}")
    if not (options.no_write or options.docx):
        OUT.mkdir(exist_ok=True)
        (OUT / "claim_table.md").write_text(claim_table(results, article), encoding="utf-8")
        (OUT / "number_scan.txt").write_text(scan_report(rows, counts), encoding="utf-8")
        print(f"written: {OUT.relative_to(ROOT)}/claim_table.md, number_scan.txt")
    return 1 if problems or failed or (options.strict and counts["NO SOURCE"]) else 0


if __name__ == "__main__":
    sys.exit(main())
