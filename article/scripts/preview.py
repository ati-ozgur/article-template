#!/usr/bin/env python3
"""Run `quarto preview` and also re-render when included files change.

    python3 scripts/preview.py
    python3 scripts/preview.py --profile elsevier

All arguments are passed on to `quarto preview`.

Quarto only watches the chapters listed in _quarto.yml. This script also watches
the abstract, authors, included files (sections/_*.qmd, tables/), images and .bib
files, and updates the modification time of index.qmd when one of them changes,
which makes the preview render again. The content of index.qmd is never modified.
"""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRIGGER = ROOT / "index.qmd"
PATTERNS = [
    "abstract.yml",
    "authors.yml",
    "double-blind-authors.yml",
    "sections/**/_*.qmd",
    "tables/**/*.qmd",
    "images/**/*",
    "references/**/*.bib",
]
POLL_SECONDS = 0.5


def snapshot() -> dict[Path, int]:
    """Modification time of every watched file."""
    times = {}
    for pattern in PATTERNS:
        for path in ROOT.glob(pattern):
            try:
                if path.is_file():
                    times[path] = path.stat().st_mtime_ns
            except FileNotFoundError:  # editors may replace a file while saving
                pass
    return times


def main() -> int:
    seen = snapshot()
    try:
        preview = subprocess.Popen(["quarto", "preview", *sys.argv[1:]], cwd=ROOT)
    except FileNotFoundError:
        print("preview: quarto not found, see https://quarto.org/docs/get-started/", file=sys.stderr)
        return 1
    try:
        while preview.poll() is None:
            time.sleep(POLL_SECONDS)
            current = snapshot()
            if current != seen:
                seen = current
                TRIGGER.touch()
        return preview.returncode
    except KeyboardInterrupt:
        return 0
    finally:
        if preview.poll() is None:
            preview.terminate()
            preview.wait()


if __name__ == "__main__":
    sys.exit(main())
