#!/usr/bin/env python3
"""Draw the IMRaD figures of the README and the website as SVG files in docs/imrad/.

    python3 article/scripts/imrad_figures.py

    hourglass.<language>.svg            the standard IMRaD structure
    sections.<language>.svg             the sections of this template in IMRaD
    method-<method>.<language>.svg      the subsections of Methods and Results for one method

Section names are read from the .qmd files: run the script again when a section changes.
"""

import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "docs" / "imrad"

LANGUAGES = ("en", "tr")
# method: profiles that turn it on
METHODS = {
    "genetic-algorithm": ("genetic-algorithm",),
    "machine-learning": ("machine-learning",),
    "deep-learning": ("machine-learning", "deep-learning"),
    "optimization": ("optimization",),
}
# part: fill, border
COLORS = {
    "I": ("#dbeafe", "#1d4ed8"),
    "M": ("#ffedd5", "#c2410c"),
    "R": ("#dcfce7", "#15803d"),
    "D": ("#f3e8ff", "#7e22ce"),
    "": ("#f3f4f6", "#6b7280"),
}
NAMES = {"I": "Introduction", "M": "Methods", "R": "Results", "D": "Discussion"}
# sections in _quarto.yml that are not in IMRaD have the part ""
PARTS = {
    "index.qmd": "I", "sections/related-works.qmd": "I", "sections/background.qmd": "I",
    "sections/problem-definition.qmd": "I", "sections/methods.qmd": "M",
    "sections/experimental-results.qmd": "R", "sections/discussion.qmd": "D", "sections/conclusion.qmd": "D",
}
TEXT = {
    "en": {
        "hourglass": {
            "I": ("Why did you do it?", "From the field to the gap and your question"),
            "M": ("What did you do, and how?", "Enough detail that others can repeat it"),
            "R": ("What did you find?", "Facts, without explanation"),
            "D": ("What does it mean?", "From your result back to the field"),
        },
        "broad": "broad", "narrow": "narrow",
        "left": "IMRaD", "right": "Sections of this template",
        "outside": "Outside IMRaD",
        "abstract": "a small IMRaD of its own", "optional": "optional",
        "statements": "Statements (CRediT, AI use, ...)", "appendices": "Appendices",
        "note": ["* The experimental setup is part of the results here, as in many computer science articles.",
                 "   Strict IMRaD puts it in Methods."],
        "general": "for every method", "specific": "only for this method",
        "parameters": "Parameters of the method",
    },
    "tr": {
        "hourglass": {
            "I": ("Neden yaptınız?", "Alandan boşluğa ve sorunuza"),
            "M": ("Ne yaptınız, nasıl yaptınız?", "Başkaları tekrarlayabilecek kadar ayrıntılı"),
            "R": ("Ne buldunuz?", "Açıklama olmadan, yalnızca bulgular"),
            "D": ("Bu ne anlama geliyor?", "Sonucunuzdan tekrar alana"),
        },
        "broad": "geniş", "narrow": "dar",
        "left": "IMRaD", "right": "Bu şablonun bölümleri",
        "outside": "IMRaD dışında",
        "abstract": "kendi içinde küçük bir IMRaD", "optional": "isteğe bağlı",
        "statements": "Statements (CRediT, AI use, ...)", "appendices": "Appendices",
        "note": ["* Deney düzeni (experimental setup), birçok bilgisayar bilimi makalesinde olduğu gibi burada",
                 "   sonuçların içindedir. Katı IMRaD yapısında Methods bölümünde yer alır."],
        "general": "her yöntem için", "specific": "yalnızca bu yöntem için",
        "parameters": "Parameters of the method",
    },
}


# ------------------------------------------------------------------- drawing
def text(x: float, y: float, content: str, size: int = 15, *, weight: str = "normal", anchor: str = "start",
         color: str = "#111827") -> str:
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
            f'fill="{color}">{escape(content)}</text>')


def box(x: float, y: float, width: float, height: float, part: str, *, dashed: bool = False) -> str:
    fill, border = COLORS[part]
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    return (f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" rx="6" fill="{fill}" '
            f'stroke="{border}" stroke-width="1.5"{dash}/>')


def svg(width: int, height: int, title: str, parts: list[str]) -> str:
    """The white background keeps the text readable on dark pages."""
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" font-family="Helvetica, Arial, sans-serif">',
        f"<title>{escape(title)}</title>",
        f'<rect width="{width}" height="{height}" rx="10" fill="#ffffff"/>',
        *parts, "</svg>", ""])


# ------------------------------------------------------------------- the .qmd files
def chapters() -> list[str]:
    config = (ROOT / "_quarto.yml").read_text(encoding="utf-8")
    block = config[config.index("  chapters:"):config.index("shorttitle:")]
    return re.findall(r"^\s*-\s*([\w./-]+\.qmd)\b", block, re.M)


def heading(path: Path) -> str:
    return re.search(r"^# (.+?)\s*(?:\{.*\})?$", path.read_text(encoding="utf-8"), re.M)[1]


def subsections(name: str, profiles: tuple[str, ...]) -> list[tuple[str, bool]]:
    """(title, only for this method) of every ## heading in a file and the files that it includes."""
    content = re.sub(r"<!--.*?-->", "", (ROOT / name).read_text(encoding="utf-8"), flags=re.S)
    content = re.sub(r'^::: \{\.content-visible when-profile="([^"]+)"\}\n(.*?)\n:::$',
                     lambda m: m[2] if m[1] in profiles else "", content, flags=re.S | re.M)
    specific = name.startswith("sections/methods/") and name.count("/") == 3
    found = []
    for match in re.finditer(r"^## (.+?)\s*(?:\{.*\})?$|\{\{<\s*include\s+/(\S+)\s*>\}\}", content, re.M):
        if match[1]:
            found.append((match[1], specific))
        elif match[2].endswith("/_parameters.qmd"):
            found.append(("parameters", True))
        elif match[2].startswith("sections/"):
            found += subsections(match[2], profiles)
    return found


# ------------------------------------------------------------------- the figures
def hourglass(language: str) -> str:
    words = TEXT[language]
    middle, wide, slim, height, top = 255, 165, 75, 92, 24
    shapes = {"I": (wide, slim), "M": (slim, slim), "R": (slim, slim), "D": (slim, wide)}
    parts = []
    for row, (part, (upper, lower)) in enumerate(shapes.items()):
        y = top + row * (height + 6)
        fill, border = COLORS[part]
        points = f"{middle - upper},{y} {middle + upper},{y} {middle + lower},{y + height} {middle - lower},{y + height}"
        parts.append(f'<polygon points="{points}" fill="{fill}" stroke="{border}" stroke-width="1.5" '
                     'stroke-linejoin="round"/>')
        parts.append(text(middle, y + height / 2 + 6, NAMES[part], 18, weight="bold", anchor="middle",
                          color=border))
        question, explanation = words["hourglass"][part]
        parts.append(text(460, y + height / 2 - 4, question, 17, weight="bold"))
        parts.append(text(460, y + height / 2 + 19, explanation, 14, color="#4b5563"))
    bottom = top + 4 * (height + 6)
    for y, word in ((top + 14, words["broad"]), (top + 2 * (height + 6) + 2, words["narrow"]),
                    (bottom - 12, words["broad"])):
        parts.append(text(24, y, word, 13, color="#6b7280"))
    return svg(810, bottom + 18, "IMRaD", parts)


def sections(language: str) -> str:
    words = TEXT[language]
    rows = [("", "Abstract", words["abstract"], False)]
    for name in chapters():
        part = PARTS.get(name, "")
        note = words["optional"] if name.endswith("background.qmd") else ""
        title = heading(ROOT / name) + (" *" if part == "R" else "")
        if name.endswith("references.qmd"):
            rows.append(("", words["statements"], "", False))
        rows.append((part, title, note, bool(note)))
    rows.append(("", words["appendices"], words["optional"], True))
    height, gap, top = 38, 8, 58
    parts = [text(125, 36, words["left"], 17, weight="bold", anchor="middle"),
             text(460, 36, words["right"], 17, weight="bold", anchor="middle")]
    start = 0
    while start < len(rows):
        end = start
        while end < len(rows) and rows[end][0] == rows[start][0]:
            end += 1
        part = rows[start][0]
        y = top + start * (height + gap)
        block = (end - start) * (height + gap) - gap
        parts.append(box(30, y, 190, block, part))
        parts.append(text(125, y + block / 2 + 6, NAMES.get(part, words["outside"]), 17 if part else 14,
                          weight="bold" if part else "normal", anchor="middle", color=COLORS[part][1]))
        for row in range(start, end):
            _, title, note, dashed = rows[row]
            y = top + row * (height + gap)
            parts.append(f'<path d="M220 {y + height / 2:g}H260" stroke="{COLORS[part][1]}" stroke-width="1.5"/>')
            parts.append(box(260, y, 400, height, part, dashed=dashed))
            parts.append(text(276, y + height / 2 + 5, title, 15, weight="bold"))
            if note:
                parts.append(text(646, y + height / 2 + 5, note, 13, anchor="end", color="#4b5563"))
        start = end
    y = top + len(rows) * (height + gap) + 16
    for line in words["note"]:
        parts.append(text(30, y, line, 13, color="#4b5563"))
        y += 18
    return svg(690, int(y), "IMRaD", parts)


def method(name: str, language: str) -> str:
    words = TEXT[language]
    columns = [("M", "sections/methods.qmd"), ("R", "sections/experimental-results.qmd")]
    height, gap, top, width = 38, 8, 74, 320
    parts, longest = [], 0
    for index, (part, file) in enumerate(columns):
        x = 24 + index * (width + 24)
        fill, border = COLORS[part]
        parts.append(f'<rect x="{x}" y="20" width="{width}" height="42" rx="6" fill="{border}"/>')
        parts.append(text(x + width / 2, 47, heading(ROOT / file), 17, weight="bold", anchor="middle", color="#ffffff"))
        items = subsections(file, METHODS[name])
        for row, (title, specific) in enumerate(items):
            y = top + row * (height + gap)
            parts.append(box(x, y, width, height, part if specific else ""))
            parts.append(text(x + 14, y + height / 2 + 5, words.get(title, title), 15,
                              weight="bold" if specific else "normal"))
        longest = max(longest, len(items))
    y = top + longest * (height + gap) + 10
    parts += [box(24, y, 22, 16, ""), text(54, y + 13, words["general"], 13, color="#4b5563"),
              box(220, y, 22, 16, "M"), box(246, y, 22, 16, "R"),
              text(276, y + 13, words["specific"], 13, color="#4b5563")]
    return svg(24 * 3 + width * 2, int(y + 34), name, parts)


def write(folder: Path) -> list[str]:
    folder.mkdir(parents=True, exist_ok=True)
    files = {}
    for language in LANGUAGES:
        files[f"hourglass.{language}.svg"] = hourglass(language)
        files[f"sections.{language}.svg"] = sections(language)
        for name in METHODS:
            files[f"method-{name}.{language}.svg"] = method(name, language)
    for name, content in files.items():
        (folder / name).write_text(content, encoding="utf-8")
    return sorted(files)


if __name__ == "__main__":
    print(f"written: {len(write(OUT))} files in {OUT.relative_to(ROOT.parent)}")
