#!/usr/bin/env python3
"""Quarto post-render script: build a submission bundle for the rendered profile.

After `quarto render --profile <p>` this creates

  _output/<p>/submission/          everything needed to compile / submit
  _output/<p>/<p>-submission.zip   the same folder, zipped

PDF profiles bundle: article.tex (kept by keep-tex), the journal class and its
companion files (.clo/.sty/logos from the class's extension folder), local style
packages used by the .tex (e.g. ecrc.sty), the images referenced by
\\includegraphics, the .bib files if the .tex reads them, and the rendered PDF.
Word profiles bundle the rendered .docx.

It also lists the writing advice (`::: {.advice-en}`) that is still in the text files,
and the placeholders, e.g. [tool], that are not filled in yet in sections/_back-matter.qmd.

Run by Quarto (see `post-render` in _quarto.yml); it reads the QUARTO_PROJECT_* variables.
"""

import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

RESOURCE_SUFFIXES = {".cls", ".clo", ".sty", ".pdf", ".eps", ".png", ".jpg"}


def find_in_extensions(root: Path, filename: str) -> Path | None:
    for path in sorted((root / "_extensions").rglob(filename)):
        return path
    return None


def extension_resources(directory: Path) -> list[Path]:
    """TeX resources shipped next to a class/style file (not in subfolders, e.g. bib/)."""
    return [p for p in sorted(directory.iterdir()) if p.is_file() and p.suffix in RESOURCE_SUFFIXES]


def latex_files_needed(root: Path, tex: str) -> list[tuple[Path, str]]:
    """Return (source, relative destination) pairs for files the .tex needs."""
    needed: list[tuple[Path, str]] = []

    m = re.search(r"\\documentclass\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", tex, re.S)
    if m:
        cls = find_in_extensions(root, m.group(1).strip() + ".cls")
        if cls:
            needed += [(p, p.name) for p in extension_resources(cls.parent)]
        else:
            print(f"  note: {m.group(1)}.cls not in _extensions, assuming TeX Live provides it")

    for group in re.findall(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", tex):
        for name in (n.strip() for n in group.split(",")):
            sty = find_in_extensions(root, name + ".sty")
            if sty:
                needed += [(p, p.name) for p in extension_resources(sty.parent)]

    for img in re.findall(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", tex):
        rel = img.strip().removeprefix("./")
        src = root / rel
        if src.exists():
            needed.append((src, rel))
        else:
            print(f"  warning: image not found: {rel}")

    # With citeproc the finished reference list is in the .tex file. The .bib files would only
    # show the reviewers entries that the article does not cite, e.g. the authors' own papers.
    if re.search(r"^\s*\\(bibliography|addbibresource)\b", tex, re.M):
        for bib in sorted((root / "references").glob("*.bib")):
            needed.append((bib, f"references/{bib.name}"))

    return needed


def active_profiles() -> set[str]:
    return {name for name in re.split(r"[,\s]+", os.environ.get("QUARTO_PROFILE", "")) if name}


def used_files(root: Path) -> list[Path]:
    """abstract.yml, the sections in the chapters list of _quarto.yml, and the files that they include."""
    active = active_profiles()
    config = (root / "_quarto.yml").read_text(encoding="utf-8")
    queue = [root / "abstract.yml"]
    queue += [root / name for name in re.findall(r"^\s*-\s*([\w./-]+\.qmd)\b", config, re.M)]
    files = []
    while queue:
        path = queue.pop(0)
        if path in files or not path.exists():
            continue
        files.append(path)
        # an include in a comment is turned off
        text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
        # a block for another profile, e.g. another method, is hidden
        text = re.sub(r'^::: \{\.content-visible when-profile="([^"]+)"\}\n(.*?)\n:::$',
                      lambda m: m[2] if m[1] in active else "", text, flags=re.S | re.M)
        for name in re.findall(r"\{\{<\s*include\s+(\S+)\s*>\}\}", text):
            queue.append(root / name.lstrip("/") if name.startswith("/") else path.parent / name)
    return sorted(files)


def report_advice(root: Path) -> None:
    """List the advice left in the text. Journal profiles remove it, so the section may be empty."""
    left = []
    for path in used_files(root):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.match(r"\s*:{3,}\s*(\{[^}]*\.)?advice", line):
                left.append(f"{path.relative_to(root)}:{number}")
    if left:
        print(f"advice: {len(left)} blocks are still in the files and are not in this output:")
        for place in left:
            print(f"  {place}")


def report_placeholders(root: Path) -> None:
    """List [placeholders] left in the back matter. Unlike the advice, they are printed."""
    path = root / "sections" / "_back-matter.qmd"
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    # drop comments, but keep their line breaks for the line numbers
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group().count("\n"), text, flags=re.S)
    left = []
    for number, line in enumerate(text.splitlines(), 1):
        # not citations [@key], links [text](url) or spans [text]{.class}
        for found in re.findall(r"\[(?!-?@)[^\]]+\](?![({])", line):
            left.append(f"{path.relative_to(root)}:{number} {found}")
    if left:
        print(f"back matter: {len(left)} placeholders are not filled in and are printed in this output:")
        for place in left:
            print(f"  {place}")


def main() -> int:
    root = Path(os.environ.get("QUARTO_PROJECT_DIR", ".")).resolve()
    out_dir = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", root / "_output")).resolve()
    outputs = [root / f for f in os.environ.get("QUARTO_PROJECT_OUTPUT_FILES", "").splitlines() if f]
    profile = out_dir.name

    if not outputs:
        print("bundle-submission: no output files, nothing to bundle")
        return 0

    # The default profile shows the writing advice. It is active together with a journal profile
    # if the journal is missing in the list of _quarto.yml.
    journals = sorted(name for name in active_profiles() - {"default"} if (root / f"_quarto-{name}.yml").exists())
    if "default" in active_profiles() and journals:
        print(f"bundle-submission: add {', '.join(journals)} to the first list under `profile: group:` in _quarto.yml, "
              "otherwise the default profile is active too and the output contains the writing advice")
        return 1

    bundle = out_dir / "submission"
    if bundle.exists():
        shutil.rmtree(bundle)
    bundle.mkdir(parents=True)

    files: list[tuple[Path, str]] = [(o, o.name) for o in outputs if o.suffix in {".pdf", ".docx"}]

    pdfs = [o for o in outputs if o.suffix == ".pdf"]
    for pdf in pdfs:
        tex_path = root / (pdf.stem + ".tex")  # keep-tex writes next to the input file
        if not tex_path.exists():
            print(f"bundle-submission: {tex_path.name} not found (is keep-tex: true set?)")
            return 1
        tex = tex_path.read_text(encoding="utf-8")
        files.append((tex_path, tex_path.name))
        files += latex_files_needed(root, tex)

    seen = set()
    for src, rel in files:
        if rel in seen:
            continue
        seen.add(rel)
        dest = bundle / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    zip_path = out_dir / f"{profile}-submission.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(bundle.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(bundle))

    print(f"bundle-submission: {len(seen)} files -> {zip_path.relative_to(root)}")
    if profile not in {"default", "audit"}:
        report_advice(root)
        report_placeholders(root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
