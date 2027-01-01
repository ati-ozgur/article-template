#!/usr/bin/env python3
"""Build a website that shows the article with its writing advice, once for each method.

    python3 scripts/build-site.py                 # all methods, in English and Turkish
    python3 scripts/build-site.py --lang en       # only in English
    python3 -m http.server -d _output/site        # then open http://localhost:8000

Writes _output/site/ with a start page and <language>/<method>/. Each version is rendered in a
temporary copy of the article, so nothing else in the project changes. Needs Quarto, but no LaTeX.
"""

import argparse
import html
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_output" / "site"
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
LANGUAGES = {"en": "English", "tr": "Türkçe"}

START_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Journal article template</title>
<style>
:root {{ color-scheme: light dark; }}
body {{ font: 1.05rem/1.6 system-ui, sans-serif; max-width: 44rem; margin: 3rem auto; padding: 0 1rem; }}
li {{ margin: .6rem 0; }}
</style>
</head>
<body>
<h1>Journal article template</h1>
<p>An example article with advice on what to write in each section.
Choose the method of your article.</p>
{lists}
<p>To write your own article, create a repository from the
<a href="{repository}">template on GitHub</a>.</p>
</body>
</html>
"""


def site_profile(language: str, method: str) -> dict:
    """Settings for the website only: title, and links to the start page, the other methods and the source."""
    # "/../" leaves the folder of this version; Quarto makes the links relative to each page
    others = [{"text": name, "href": f"/../{folder}/index.html"} for folder, (_, name, _) in METHODS.items()]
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
                "left": [{"text": "All versions", "href": "/../../index.html"}, {"text": "Method", "menu": others}],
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
                             cwd=copy, capture_output=True, text=True)
        if run.returncode != 0:
            return (run.stdout + run.stderr)[-3000:]
        shutil.copytree(copy / "_output" / "default", SITE / language / method,
                        ignore=shutil.ignore_patterns("submission", "*-submission.zip"))
    return None


def start_page(languages: list[str]) -> str:
    lists = []
    for language in languages:
        if len(languages) > 1:
            lists.append(f"<h2>{LANGUAGES[language]}</h2>")
        items = [f'<li><a href="{language}/{folder}/index.html">{html.escape(name)}</a><br>{html.escape(text)}</li>'
                 for folder, (_, name, text) in METHODS.items()]
        lists.append("<ul>\n" + "\n".join(items) + "\n</ul>")
    return START_PAGE.format(lists="\n".join(lists), repository=REPOSITORY)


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
    print(f"written: {SITE.relative_to(ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
