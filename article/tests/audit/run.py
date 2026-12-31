#!/usr/bin/env python3
"""Test scripts/audit: run it on the small article in tests/audit/article and variations of it.

    python3 tests/audit/run.py            # compare with tests/audit/expected
    python3 tests/audit/run.py --update   # write tests/audit/expected again, then review the diff

Needs Quarto. Works in temporary folders.
"""

import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts" / "audit"))

from registry import en, tr  # noqa: E402


class Project:
    """A copy of the test article with the audit of the template."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        shutil.copytree(HERE / "article", folder)
        for name in ("audit.py", "registry.py", "text.py"):
            shutil.copy(ROOT / "scripts" / "audit" / name, folder / "scripts" / "audit")
        shutil.copy(ROOT / "_quarto-audit.yml", folder)

    def replace(self, name: str, old: str, new: str) -> None:
        path = self.folder / name
        text = path.read_text(encoding="utf-8")
        assert old in text, f"{name}: {old}"
        path.write_text(text.replace(old, new), encoding="utf-8")

    def correct(self) -> "Project":
        """Remove the planted errors."""
        self.replace("sections/results.qmd", "98,0", "99,0")
        claims = self.folder / "scripts/audit/claims.py"
        kept = claims.read_text(encoding="utf-8").split("# a copy is missing")[0]
        claims.write_text(kept, encoding="utf-8")
        return self

    def audit(self, *options: str) -> tuple[int, str]:
        run = subprocess.run([sys.executable, "scripts/audit/audit.py", *options], cwd=self.folder,
                             capture_output=True, text=True)
        return run.returncode, run.stdout + run.stderr


def expect(condition: bool, message: str, output: str = "") -> list[str]:
    return [] if condition else [f"{message}\n{output}"]


def planted_errors(p: Project) -> list[str]:
    code, output = p.audit()
    results = {"console.txt": output}
    for name in ("claim_table.md", "number_scan.txt"):
        results[name] = (p.folder / "scripts/audit/out" / name).read_text(encoding="utf-8")
    problems = expect(code == 1, "exit code must be 1", output)
    for name, text in results.items():
        expected = HERE / "expected" / name
        if "--update" in sys.argv:
            expected.write_text(text, encoding="utf-8")
        elif text != expected.read_text(encoding="utf-8"):
            problems.append(f"{name} differs from expected:\n{text}")
    return problems


def correct_article(p: Project) -> list[str]:
    code, output = p.correct().audit()
    strict, _ = p.audit("--strict")
    return (expect(code == 0, "correct article must pass", output)
            + expect(strict == 1, "--strict must fail on the unexplained number"))


def changed_data(p: Project) -> list[str]:
    p.correct().replace("data/results.json", "94.52", "93.1")
    code, output = p.audit()
    places = ["abstract.yml:2", "index.qmd:4", "index.qmd:8", "sections/results.qmd:5", "sections/appendix.qmd:3"]
    return (expect(code == 1, "changed data must fail", output)
            + [f"no mismatch at {place}\n{output}" for place in places if f"MISMATCH: {place} " not in output])


def reworded_sentence(p: Project) -> list[str]:
    p.correct().replace("sections/appendix.qmd", "başarı vermiştir", "oranında başarılıdır")
    code, output = p.audit()
    return expect(code == 1 and "K01: NOT FOUND: 4 matches" in output, "reworded copy must be reported", output)


def no_claims(p: Project) -> list[str]:
    shutil.copy(ROOT / "scripts/audit/claims.py", p.folder / "scripts/audit/claims.py")
    shutil.copy(ROOT / "scripts/audit/sources.py", p.folder / "scripts/audit/sources.py")
    if "\nS(" in (ROOT / "scripts/audit/claims.py").read_text(encoding="utf-8"):
        (p.folder / "scripts/audit/claims.py").write_text(
            "CONSTANTS, RESULT_FILES, HISTORY_SECTIONS, SECTION_LANGUAGES = [], [], [], {}\n", encoding="utf-8")
    code, output = p.audit()
    return expect(code == 0 and "claims: 0" in output and " 0 NO SOURCE" not in output,
                  "empty claims.py must give a number scan", output)


def registry_mistakes(p: Project) -> list[str]:
    p.correct()
    with open(p.folder / "scripts/audit/sources.py", "a", encoding="utf-8") as f:
        f.write("\n\ndef runs():\n    return [12765]\n")
    with open(p.folder / "scripts/audit/claims.py", "a", encoding="utf-8") as f:
        f.write('\n\ndef helper():\n    return 1\n\n\nS("K02", "Same id", "", runs, [r"Toplam " + tr.B])\n')
    code, output = p.audit()
    wanted = ["defined twice in sources.py: runs", "function in claims.py, move it to sources.py: helper",
              "claim id used twice: K02"]
    return expect(code == 1 and all(w in output for w in wanted), "registry mistakes must be reported", output)


def number_formats(_: Project) -> list[str]:
    cases = [(tr, "12 765", 12765, 0.5), (tr, "12.765", 12765, 0.5), (tr, "1.353,5", 1353.5, 0.05),
             (tr, "−7,3", -7.3, 0.05), (tr, "11,36", 11.36, 0.005), (tr, r"7,4\times10^{9}", 7.4e9, 5e7),
             (en, "12,765", 12765, 0.5), (en, "2.71", 2.71, 0.005), (en, "7.4 × 10^{-3}", 7.4e-3, 5e-5)]
    problems = [f"{text}: {language.parse(text)}" for language, text, value, rounding in cases
                if any(abs(a - b) > 1e-9 * max(1, abs(b)) for a, b in zip(language.parse(text), (value, rounding)))]
    scans = [(tr, "%94,5–99,0 ve 0,5-0,7", ["94,5", "99,0", "0,5", "0,7"]),
             (tr, "COVID-19, N3, x_{2}, −4 ile 2.385,7", ["−4", "2.385,7"]),
             (en, "in 2020, 100 runs of 45/100 (1.5×)", ["2020", "100", "45", "100", "1.5"]),
             (en, r"10^{-12} and 3\times10^{5} at 50ms.", ["10^{-12}", r"3\times10^{5}", "50"])]
    return problems + [f"{text}: {language.ANY.findall(text)}" for language, text, found in scans
                       if language.ANY.findall(text) != found]


TESTS = [planted_errors, correct_article, changed_data, reworded_sentence, no_claims, registry_mistakes, number_formats]


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool:
        outcomes = pool.map(lambda test: test(Project(Path(tmp) / test.__name__)), TESTS)
        failed = 0
        for test, problems in zip(TESTS, outcomes):
            print(f"{'FAILED' if problems else 'ok':7}{test.__name__}")
            for problem in problems:
                print("    " + problem.replace("\n", "\n    "))
            failed += bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
