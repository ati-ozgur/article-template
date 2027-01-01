"""The article text as the reader sees it, with the source file and line of every word.

Quarto renders the article to Word (profile "audit"), so section, table and figure numbers are
Quarto's own. Pandoc then reads the Word file back. All text becomes one string with single
spaces (Text.text), so patterns do not depend on line breaks.
"""

import bisect
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RENDER_DIR = ROOT / "_output" / "audit"
STAMP = RENDER_DIR / "sources.sha256"
# Everything that can change the rendered text
SOURCE_PATTERNS = ["*.qmd", "*.yml", "sections/**/*.qmd", "tables/**/*.qmd", "references/**/*.bib",
                   "csl/*.csl", "filters/*"]
QUOTES = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"'})
CAPTION = re.compile(r"\w+ [\dA-Z.]+:(?= )")
NOT_TEXT = {"Bibliography", "Author", "Title", "Subtitle", "Date"}


# ------------------------------------------------------------------------------- rendering
def _fingerprint() -> str:
    digest = hashlib.sha256()
    for path in sorted({p for pattern in SOURCE_PATTERNS for p in ROOT.glob(pattern) if p.is_file()}):
        digest.update(str(path.relative_to(ROOT)).encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def render(method: str = "") -> Path:
    """Render the article to Word; the last render is used again if no source file changed.

    method: method profiles, e.g. "machine-learning,deep-learning"; empty = the default of _quarto.yml.
    """
    profile = f"audit,{method}" if method else "audit"
    fingerprint = f"{_fingerprint()} {profile}"
    existing = sorted(RENDER_DIR.glob("*.docx"))
    if existing and STAMP.exists() and STAMP.read_text() == fingerprint:
        return existing[0]
    for old in existing:
        old.unlink()
    run = subprocess.run(["quarto", "render", "--profile", profile], cwd=ROOT, capture_output=True, text=True)
    outputs = sorted(RENDER_DIR.glob("*.docx"))
    if run.returncode != 0 or not outputs:
        sys.exit(f"audit: quarto render failed\n{(run.stdout + run.stderr)[-3000:]}")
    STAMP.write_text(fingerprint)
    return outputs[0]


def _read_docx(path: Path) -> list:
    run = subprocess.run(["quarto", "pandoc", "-f", "docx+styles", "-t", "json", str(path)],
                         capture_output=True, text=True)
    if run.returncode != 0:
        sys.exit(f"audit: cannot read {path}\n{run.stderr}")
    return json.loads(run.stdout)["blocks"]


# ------------------------------------------------------------------- Pandoc document -> blocks
# A block is a list of (string, skip); skip = the number scan ignores it (references, code).
def _clean_math(tex: str) -> str:
    tex = tex.replace("{,}", ",").replace("\\,", " ")
    tex = re.sub(r"(\\[A-Za-z]+)\s+(?=[A-Za-z])", "\\1\0", tex)  # \sigma x keeps its space
    return re.sub(r"\s+", "", tex).replace("\0", " ")


def _inlines(elements: list, notes: list, skip: bool = False) -> list[tuple[str, bool]]:
    out = []
    for el in elements:
        kind, content = el["t"], el.get("c")
        if kind == "Str":
            out.append((content, skip))
        elif kind in ("Space", "SoftBreak", "LineBreak"):
            out.append((" ", skip))
        elif kind == "Math":
            out.append((_clean_math(content[1]), skip))
        elif kind == "Code":
            out.append((content[1], True))
        elif kind in ("Superscript", "Subscript"):
            mark = "^{" if kind == "Superscript" else "_{"
            out += [(mark, skip), *_inlines(content, notes, skip), ("}", skip)]
        elif kind == "Link":
            url = content[2][0]
            inner = _inlines(content[1], notes)
            internal = url.startswith("#")  # citation or cross-reference
            shows_url = "".join(s for s, _ in inner).strip() in (url, url.removeprefix("mailto:"))
            out += [(s, skip or k or internal or shows_url) for s, k in inner]
        elif kind == "Quoted":
            out += [("'", skip), *_inlines(content[1], notes, skip), ("'", skip)]
        elif kind in ("Span", "Cite"):
            out += _inlines(content[1], notes, skip)
        elif kind in ("Emph", "Strong", "Underline", "Strikeout", "SmallCaps"):
            out += _inlines(content, notes, skip)
        elif kind == "Note":
            notes.append(content)
    return out


def _rows(table: list) -> list:
    _, _, _, head, bodies, foot = table
    return head[1] + [row for body in bodies for row in body[2] + body[3]] + foot[1]


def _blocks(elements: list) -> list[tuple[str, list[tuple[str, bool]]]]:
    """[(kind, pieces)], kind is "heading", "abstract" (its heading) or "text"."""
    out = []
    notes: list = []
    for el in elements:
        kind, content = el["t"], el.get("c")
        if kind in ("Para", "Plain"):
            out.append(("text", _inlines(content, notes)))
        elif kind == "LineBlock":
            out += [("text", _inlines(line, notes)) for line in content]
        elif kind == "Header":
            out.append(("heading", _inlines(content[2], notes)))
        elif kind == "Div":
            style = dict(content[0][2]).get("custom-style")
            if style == "Abstract Title":
                out += [("abstract", pieces) for _, pieces in _blocks(content[1])]
            elif style not in NOT_TEXT:
                out += _blocks(content[1])
        elif kind == "BlockQuote":
            out += _blocks(content)
        elif kind == "BulletList":
            out += [b for item in content for b in _blocks(item)]
        elif kind == "OrderedList":
            out += [b for item in content[1] for b in _blocks(item)]
        elif kind == "DefinitionList":
            for term, definitions in content:
                out.append(("text", _inlines(term, notes)))
                out += [b for d in definitions for b in _blocks(d)]
        elif kind == "Figure":
            out += _blocks(content[2]) + _blocks(content[1][1])
        elif kind == "Table":
            out += _blocks(content[1][1])
            for _, cells in _rows(content):
                if len(cells) == 1:  # Quarto puts captioned tables and figures in a one-cell table
                    out += _blocks(cells[0][4])
                    continue
                row = [("|", False)]
                for cell in cells:
                    for _, pieces in _blocks(cell[4]):
                        row += [(" ", False), *pieces]
                    row += [(" |", False)]
                out.append(("text", row))
        while notes:
            out += _blocks(notes.pop(0))
    return out


# ------------------------------------------------------------------------------ source files
def _source_files() -> list[Path]:
    """The .qmd and metadata files listed in _quarto.yml, and the files they include."""
    config = (ROOT / "_quarto.yml").read_text(encoding="utf-8")
    listed = re.findall(r"^\s*-\s+(?:part:\s*)?[\"']?([\w./-]+\.(?:qmd|yml))\b", config, re.M)
    files, queue = [], [ROOT / name for name in listed]
    while queue:
        path = queue.pop(0)
        if path in files or not path.is_file():
            continue
        files.append(path)
        for name in re.findall(r"\{\{<\s*include\s+(\S+)\s*>\}\}", path.read_text(encoding="utf-8")):
            queue.append(ROOT / name.lstrip("/") if name.startswith("/") else path.parent / name)
    return files


def _word(token: str) -> str:
    """A word without Markdown marks and punctuation, equal in the source and in the printed text."""
    token = token.translate(QUOTES).replace("{,}", ",").lower()
    return re.sub(r"[^\w.,]", "", token).strip(".,_")


class SourceIndex:
    """Finds the file and line of a printed word by looking up the words around it."""

    LONGEST = 8

    def __init__(self) -> None:
        self.words: list[str] = []
        self.places: list[tuple[str, int]] = []
        for path in _source_files():
            source = path.read_text(encoding="utf-8")
            source = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), source, flags=re.S)
            for number, line in enumerate(source.split("\n"), 1):
                for token in line.split():
                    if word := _word(token):
                        self.words.append(word)
                        self.places.append((str(path.relative_to(ROOT)), number))
            self.words.append("\0")  # no match across files
            self.places.append(("", 0))
        self._grams: dict[int, dict[tuple, list[int]]] = {}

    def _find(self, gram: tuple) -> list[int]:
        size = len(gram)
        if size not in self._grams:
            table: dict[tuple, list[int]] = {}
            for i in range(len(self.words) - size + 1):
                table.setdefault(tuple(self.words[i:i + size]), []).append(i)
            self._grams[size] = table
        return self._grams[size].get(gram, [])

    def locate(self, words: list[str], at: int, in_abstract: bool) -> str | None:
        """file:line of words[at]; several places joined with "or" if the text occurs more than once.

        The abstract is in a metadata file (.yml), all other text is not.
        """
        for size in range(min(self.LONGEST, len(words)), 0, -1):
            places = []
            for start in range(max(0, at - size + 1), min(at, len(words) - size) + 1):
                found = {self.places[i + at - start] for i in self._find(tuple(words[start:start + size]))}
                found = {p for p in found if p[0].endswith(".yml") == in_abstract} or found
                if len(found) == 1:
                    return "{}:{}".format(*found.pop())
                places += [p for p in sorted(found) if p not in places]
            if places:
                return " or ".join(f"{f}:{n}" for f, n in places[:3])
        return None


# -------------------------------------------------------------------------------- the text
class Text:
    """text: the whole article in one string; skip[i]: the number scan ignores character i."""

    def __init__(self, docx: Path, with_sources: bool = True) -> None:
        parts: list[str] = []
        self.skip: list[bool] = []
        self._heading_starts, self._headings, self._abstracts = [], [], set()
        for kind, pieces in _blocks(_read_docx(docx)):
            chars = [(c, k) for string, k in pieces for c in string.translate(QUOTES)]
            string, skip = self._squeeze(chars)
            if not string:
                continue
            if kind != "text":
                if kind == "abstract":
                    self._abstracts.add(len(self._headings))
                self._heading_starts.append(len(self.skip))
                self._headings.append(self._label(string))
                number = re.match(r"[\dA-Z]+(?:\.\d+)*\.? ", string)
                skip[:number.end() if number else 0] = [True] * (number.end() if number else 0)
            elif caption := CAPTION.match(string):
                skip[:caption.end()] = [True] * caption.end()
            parts.append(string)
            self.skip += [*skip, True]  # True: the space between two blocks
        self.text = " ".join(parts)
        self._index = SourceIndex() if with_sources else None
        tokens = [(m.start(), _word(m.group(0))) for m in re.finditer(r"\S+", self.text)]
        self._token_starts = [start for start, word in tokens if word]
        self._words = [word for _, word in tokens if word]

    @staticmethod
    def _squeeze(chars: list[tuple[str, bool]]) -> tuple[str, list[bool]]:
        out: list[tuple[str, bool]] = []
        for char, skip in chars:
            if char.isspace():  # also non-breaking and thin spaces
                if out and out[-1][0] != " ":
                    out.append((" ", skip))
            else:
                out.append((char, skip))
        while out and out[-1][0] == " ":
            out.pop()
        return "".join(c for c, _ in out), [k for _, k in out]

    @staticmethod
    def _label(heading: str) -> str:
        """"4.2 Results" -> "4.2"; "Abstract" -> "Abstract"."""
        number = re.match(r"(\d+(?:\.\d+)*)\.? ", heading)
        return number.group(1) if number else heading

    def section(self, offset: int) -> str:
        i = bisect.bisect_right(self._heading_starts, offset) - 1
        return self._headings[i] if i >= 0 else "start"

    def place(self, offset: int) -> str:
        """Source file:line of a character; its text if the source cannot be found."""
        in_abstract = bisect.bisect_right(self._heading_starts, offset) - 1 in self._abstracts
        i = bisect.bisect_right(self._token_starts, offset) - 1
        if self._index and self._words:
            for at in (i, i - 1, i + 1, i - 2, i + 2):  # a word next to it if it is e.g. a reference
                if 0 <= at < len(self._words) and (place := self._index.locate(self._words, at, in_abstract)):
                    return place
        return f"\"…{self.text[max(0, offset - 25):offset + 15]}…\""
