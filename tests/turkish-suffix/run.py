#!/usr/bin/env python3
"""Test filters/turkish-suffix.lua: render a Turkish document and compare the suffixes.

    python3 tests/turkish-suffix/run.py                 # html, docx and pdf
    python3 tests/turkish-suffix/run.py html docx       # without LaTeX

Needs Quarto and, for pdf, LaTeX and pdftotext. Works in a temporary folder.
"""

import html
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILTER_FILES = ["turkish-suffix.lua", "turkish-suffix-words.json"]

# number: locative, genitive, dative, accusative, instrumental (written by hand, not computed)
NUMBERS = {
    1: "de in e i le", 2: "de nin ye yi yle", 3: "te ün e ü le", 4: "te ün e ü le",
    5: "te in e i le", 6: "da nın ya yı yla", 7: "de nin ye yi yle", 8: "de in e i le",
    9: "da un a u la", 10: "da un a u la", 13: "te ün e ü le", 16: "da nın ya yı yla",
    20: "de nin ye yi yle", 30: "da un a u la", 40: "ta ın a ı la", 50: "de nin ye yi yle",
    60: "ta ın a ı la", 70: "te in e i le", 80: "de in e i le", 90: "da ın a ı la",
    100: "de ün e ü le",
}

# (source, expected). {html} / {pdf} variants are a dict; Word gives the same text as HTML.
CASES = [
    # the examples of the handoff note
    ("Tablo [-@tbl-n4]'ndeki", "Tablo 4’teki"),
    ("Tablo [-@tbl-n6]'in", "Tablo 6’nın"),
    ("Tablo [-@tbl-n7]'daki", "Tablo 7’deki"),
    ("bölüm [-@sec-besinci]'deki", "bölüm 1.5’teki"),
    ("Tablo [-@tbl-n7]'nde", "Tablo 7’de"),
    ("Ek [-@sec-ek]'dadır", {"html": "Ek 3’tedir", "pdf": "Ek A’dadır"}),
    ("Ek [-@sec-ek-b]'dadır", {"html": "Ek 4’tedir", "pdf": "Ek B’dedir"}),
    ("Ek [-@sec-ek-alt]'de", {"html": "Ek 3.1’de", "pdf": "Ek A.1’de"}),
    # other forms
    ("@tbl-n6'ten", "Tablo 6’dan"),
    ("@tbl-n3'den", "Tablo 3’ten"),
    ("@tbl-n10'dedir", "Tablo 10’dadır"),
    ("@tbl-n40'dadır", "Tablo 40’tadır"),
    ("@sec-alt-uc'deki", "Bölüm 1.5.1’deki"),
    ("@tbl-n9'e kadar", "Tablo 9’a kadar"),
    ("@fig-a'da", "Şekil 1’de"),
    ("@eq-a'da", "Denklem 1’de"),
    # apostrophes, punctuation, formatting, lists and ranges
    ("(@tbl-n4’deki).", "(Tablo 4’teki)."),
    ("@tbl-n4'de; sonra", "Tablo 4’te; sonra"),
    ("**@tbl-n4**'de", "Tablo 4’te"),
    ("Tablo [-@tbl-n1]–[-@tbl-n6]'deki", "Tablo 1–6’daki"),
    ("[-@tbl-n1] ve [-@tbl-n6]'deki", "1 ve 6’daki"),
    ("[@tbl-n1; @tbl-n6]'de", "Tablo 1, Tablo 6’da"),
    ("@tbl-n4'de 'alıntı' ve @tbl-n6'de", "Tablo 4’te ‘alıntı’ ve Tablo 6’da"),
    # left alone
    ("@tbl-n4'ünde", "Tablo 4’ünde"),
    ("@tbl-n4 sonra", "Tablo 4 sonra"),
    ("@tbl-yok'de", "?@tbl-yok’de"),
    ("Ankara'de", "Ankara’de"),
]


def cases() -> list[tuple[str, str | dict[str, str]]]:
    rows = list(CASES)
    for number, forms in NUMBERS.items():
        # typed with the wrong harmony on purpose
        for typed, right in zip("ta ün a ü la".split(), forms.split()):
            rows.append((f"@tbl-n{number}'{typed}", f"Tablo {number}’{right}"))
    return rows


def document() -> str:
    parts = ["""---
title: Deneme
lang: tr
number-sections: true
crossref:
  eq-prefix: Denklem
format:
  html: default
  docx: default
  pdf:
    documentclass: article
filters:
  - path: turkish-suffix.lua
    at: post-quarto
---

# Birinci {#sec-bir}
"""]
    for i in range(1, 5):
        parts.append(f"## Alt {i}\n")
    parts.append("## Alt 5 {#sec-besinci}\n\n### Derin {#sec-alt-uc}\n\n# Denemeler\n")
    for i, (source, _) in enumerate(cases()):
        parts.append(f"BAS{i}: {source} :SON\n")
    parts.append("$$ x = 1 $$ {#eq-a}\n\n::: {#fig-a}\nŞekil\n\nBaşlık BASX: @tbl-n6'de :SON\n:::\n")
    for i in range(1, 101):
        parts.append(f"| a |\n|---|\n| {i} |\n\n: Tablo {{#tbl-n{i}}}\n")
        if i % 15 == 0:
            parts.append("```{=latex}\n\\clearpage\n```\n")
    parts.append("```{=latex}\n\\appendix\n```\n\n# Ek bir {#sec-ek}\n\n## Ek alt {#sec-ek-alt}\n\n# Ek iki {#sec-ek-b}\n")
    return "\n".join(parts)


def rendered_text(folder: Path, fmt: str) -> tuple[str, str]:
    work = folder / fmt
    work.mkdir()
    for name in FILTER_FILES:
        shutil.copy(ROOT / "filters" / name, work)
    (work / "test.qmd").write_text(document(), encoding="utf-8")
    run = subprocess.run(["quarto", "render", "test.qmd", "--to", fmt], cwd=work,
                         capture_output=True, text=True)
    log = run.stdout + run.stderr
    if run.returncode != 0:
        raise RuntimeError(f"{fmt}: render failed\n{log[-3000:]}")
    if fmt == "html":  # Pandoc's plain writer would drop figure captions
        return html.unescape(re.sub(r"<[^>]+>", "", (work / "test.html").read_text(encoding="utf-8"))), log
    if fmt == "pdf":
        command = ["pdftotext", "-raw", "test.pdf", "-"]
    else:
        command = ["quarto", "pandoc", f"test.{fmt}", "-t", "plain", "--wrap=none"]
    text = subprocess.run(command, cwd=work, capture_output=True, text=True, check=True).stdout
    return text, log


def check(folder: Path, fmt: str) -> list[str]:
    text, log = rendered_text(folder, fmt)
    text = re.sub(r"\s+", " ", text.replace("**", "").replace("\u00a0", " "))
    found = dict(re.findall(r"BAS(\w+): (.*?) :SON", text))
    problems = []
    expected_rows = [(str(i), s, e) for i, (s, e) in enumerate(cases())]
    expected_rows.append(("X", "caption: @tbl-n6'de", "Tablo 6’da"))
    for key, source, expected in expected_rows:
        if isinstance(expected, dict):
            expected = expected["pdf" if fmt == "pdf" else "html"]
        if found.get(key) != expected:
            problems.append(f"{fmt}: {source}\n    expected {expected}\n    got      {found.get(key)}")
    if "unknown suffix after @tbl-n4: 'ünde" not in log:
        problems.append(f"{fmt}: no warning for the unknown suffix 'ünde")
    print(f"{fmt}: {len(expected_rows)} cases, {len(problems)} problems")
    return problems


def main() -> int:
    formats = sys.argv[1:] or ["html", "docx", "pdf"]
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor() as pool:
        problems = sum(pool.map(lambda f: check(Path(tmp), f), formats), [])
    print("\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
