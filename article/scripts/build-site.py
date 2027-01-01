#!/usr/bin/env python3
"""Build a website that shows the article with its writing advice, once for each method.

    python3 scripts/build-site.py                 # all methods, in English and Turkish
    python3 scripts/build-site.py --lang en       # only in English
    python3 -m http.server -d _output/site        # then open http://localhost:8000

Writes _output/site/ with a start page, the pages of docs/ and <language>/<method>/. Each version is rendered in a
temporary copy of the article, so nothing else in the project changes. Needs Quarto, but no LaTeX.
"""

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import imrad_figures

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_output" / "site"
DOCS = ROOT.parent / "docs"
REPOSITORY = "https://github.com/ati-ozgur/article-template"
JOBS = 4  # versions rendered at the same time

# folder: (profiles, name, description)
METHODS = {
    "genetic-algorithm": ("genetic-algorithm", "Genetic algorithm", "Genome, fitness function and genetic operators."),
    "machine-learning": ("machine-learning", "Machine learning", "Data preparation, validation, model and training."),
    "deep-learning": ("machine-learning,deep-learning", "Deep learning",
                      "Machine learning with the architecture of a neural network."),
    "optimization": ("optimization,scheduling", "Heuristics and exact methods",
                     "Algorithm, exact method and complexity, with a scheduling example."),
}
# pages in docs/<name>.<language>.md
PAGES = {
    "scientific-article": ("What is a scientific article?", "A tiny addition to knowledge: article, master's thesis and PhD."),
    "journal-finder": ("Journal finders", "Find journals for your article: Elsevier, Springer, IEEE and Wiley."),
    "journal-profiling": ("Journal profiling", "Does the journal fit your article, and what are its rules?"),
    "imrad": ("IMRaD", "The structure of a research article, with figures."),
    "plagiarism": ("Plagiarism", "What it is, how to avoid it, and why stock sentences are allowed."),
    "ai-usage": ("Using AI tools", "How to declare AI use, what to check, and the rules for AI tools."),
    "tools": ("Tools", "JabRef for references, Tables Generator for tables, Mermaid for diagrams."),
}
LANGUAGES = {"en": "English", "tr": "Türkçe"}
# the start page in Turkish: folder: (name, description)
TURKISH = {
    "scientific-article": ("Bilimsel makale nedir?", "Bilgiye küçücük bir ekleme: makale, yüksek lisans tezi ve doktora."),
    "journal-finder": ("Dergi bulma araçları", "Makaleniz için dergi bulun: Elsevier, Springer, IEEE ve Wiley."),
    "journal-profiling": ("Dergi profili çıkarma", "Dergi makalenize uygun mu ve kuralları neler?"),
    "imrad": ("IMRaD", "Araştırma makalesinin yapısı, şekillerle."),
    "plagiarism": ("İntihal", "Nedir, nasıl kaçınılır ve kalıp cümleler neden serbesttir."),
    "ai-usage": ("Yapay zeka araçlarını kullanma", "Kullanımın beyanı, neler kontrol edilmeli ve araçlar için kurallar."),
    "tools": ("Araçlar", "Kaynaklar için JabRef, tablolar için Tables Generator, diyagramlar için Mermaid."),
    "genetic-algorithm": ("Genetik algoritma", "Genom, uygunluk fonksiyonu ve genetik operatörler."),
    "machine-learning": ("Makine öğrenmesi", "Veri hazırlama, doğrulama, model ve eğitim."),
    "deep-learning": ("Derin öğrenme", "Makine öğrenmesi ve sinir ağının mimarisi."),
    "optimization": ("Sezgisel ve kesin yöntemler", "Algoritma, kesin yöntem ve karmaşıklık; çizelgeleme örneğiyle."),
}

PAGE = """<!DOCTYPE html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ color-scheme: light dark; }}
body {{ font: 1.05rem/1.6 system-ui, sans-serif; max-width: 52rem; margin: 3rem auto; padding: 0 1rem; }}
li {{ margin: .6rem 0; }}
img {{ max-width: 100%; height: auto; }}
table {{ border-collapse: collapse; }}
th, td {{ border: 1px solid #9ca3af; padding: .4rem .6rem; text-align: left; vertical-align: top; }}
pre {{ overflow-x: auto; }}
blockquote {{ margin: 1rem 0; padding-left: 1rem; border-left: 4px solid #1d4ed8; }}
pre.mermaid {{ background: #fff; color: #fff; border-radius: 10px; padding: 1rem; text-align: center; }}
</style>
</head>
<body>
{content}
</body>
</html>
"""
# draws the ```mermaid blocks of docs/, which GitHub draws itself
MERMAID = """<script src="../mermaid.min.js"></script>
<script>mermaid.initialize({startOnLoad: true});</script>
"""


def site_profile(language: str, method: str) -> dict:
    """Settings for the website only: title, and links to the start page, the other methods and the source."""
    # "/../" leaves the folder of this version; Quarto makes the links relative to each page
    others = [{"text": name, "href": f"/../{folder}/index.html"} for folder, (_, name, _) in METHODS.items()]
    guides = [{"text": name, "href": f"/../{page}.html"} for page, (name, _) in PAGES.items()]
    return {
        "advice-lang": language,
        "description": "Example article with writing advice",
        "book": {
            "title": f"Journal article template: {METHODS[method][1].lower()}",
            "repo-url": REPOSITORY,
            "repo-subdir": "article",
            "repo-actions": ["source"],
            "navbar": {
                "title": "Journal article template",
                "left": [{"text": "All versions", "href": "/../../index.html"},
                         {"text": "Guides", "menu": guides},
                         {"text": "Method", "menu": others}],
            },
        },
    }


def build(language: str, method: str) -> str | None:
    """Render one version; returns the error output if it fails."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "article"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("_output", ".quarto", "*_files", "__pycache__"))
        # JSON is valid YAML
        (copy / "_quarto-site.yml").write_text(json.dumps(site_profile(language, method)), encoding="utf-8")
        run = subprocess.run(["quarto", "render", "--to", "html", "--profile", f"site,default,{METHODS[method][0]}"],
                             cwd=copy, capture_output=True, text=True,
                             # versions rendered at the same time must not share Quarto's cache: "database is locked"
                             env=os.environ | {"XDG_CACHE_HOME": str(Path(folder) / "cache")})
        if run.returncode != 0:
            return (run.stdout + run.stderr)[-3000:]
        shutil.copytree(copy / "_output" / "default", SITE / language / method,
                        ignore=shutil.ignore_patterns("submission", "*-submission.zip"))
    return None


def start_page(languages: list[str]) -> str:
    content = ["<h1>Journal article template</h1>",
               "<p>An example article with advice on what to write in each section.",
               "Choose the method of your article.</p>"]
    for language in languages:
        if len(languages) > 1:
            content.append(f"<h2>{LANGUAGES[language]}</h2>")
        entries = PAGES | {folder: (name, text) for folder, (_, name, text) in METHODS.items()}
        if language == "tr":
            entries |= TURKISH
        items = []
        for folder, (name, text) in entries.items():
            page = f"{folder}.html" if folder in PAGES else f"{folder}/index.html"
            items.append(f'<li><a href="{language}/{page}">{html.escape(name)}</a><br>{html.escape(text)}</li>')
        content += ["<ul>", *items, "</ul>"]
    content.append(f'<p>To write your own article, create a repository from the <a href="{REPOSITORY}">template on GitHub</a>.</p>')
    return PAGE.format(language="en", title="Journal article template", content="\n".join(content))


def docs_page(name: str, language: str) -> str:
    source = DOCS / f"{name}.{language}.md"
    run = subprocess.run(["quarto", "pandoc", "-f", "gfm-implicit_figures", "-t", "html", str(source)],
                         capture_output=True, text=True, check=True)
    title = source.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
    back = '<p><a href="../index.html">Journal article template</a></p>\n'
    # links between the pages: imrad.en.md on GitHub is imrad.html here
    content = run.stdout.replace(f'.{language}.md"', '.html"')
    if '<pre class="mermaid">' in content:
        content = re.sub(r'<pre class="mermaid"><code>(.*?)</code></pre>', r'<pre class="mermaid">\1</pre>', content, flags=re.S) + MERMAID
    return PAGE.format(language=language, title=html.escape(title), content=back + content)


def mermaid_script() -> Path:
    """The Mermaid library that comes with Quarto."""
    share = subprocess.run(["quarto", "--paths"], capture_output=True, text=True, check=True).stdout.splitlines()[1]
    return Path(share) / "formats" / "html" / "mermaid" / "mermaid.min.js"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the website with all methods.")
    parser.add_argument("--lang", nargs="+", choices=LANGUAGES, default=list(LANGUAGES), help="languages of the advice (default: all)")
    languages = list(dict.fromkeys(parser.parse_args().lang))

    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    versions = [(language, method) for language in languages for method in METHODS]
    failed = False
    with ThreadPoolExecutor(JOBS) as pool:
        for (language, method), error in zip(versions, pool.map(lambda version: build(*version), versions)):
            print(f"{'failed' if error else 'ok    '} {language}/{method}")
            if error:
                failed = True
                print(error, file=sys.stderr)
    (SITE / "index.html").write_text(start_page(languages), encoding="utf-8")
    shutil.copy(mermaid_script(), SITE / "mermaid.min.js")
    for language in languages:
        for name in PAGES:
            (SITE / language / f"{name}.html").write_text(docs_page(name, language), encoding="utf-8")
        shutil.copytree(DOCS / "scientific-article", SITE / language / "scientific-article")
        imrad_figures.write(SITE / language / "imrad")
    print(f"written: {SITE.relative_to(ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
