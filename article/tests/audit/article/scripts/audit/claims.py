from registry import O, S, en, tr
from sources import *  # noqa: F403

RESULT_FILES = ["*.json", "*.csv"]
CONSTANTS = [50, 0.25, 0.5, 1]
HISTORY_SECTIONS = ["1"]
SECTION_LANGUAGES = {"Abstract": "en"}

# one stale copy in sections/results.qmd
S("K01", "Success of method A", "results.json", success,
  [(r"[Yy]öntem A %" + tr.D + "–" + tr.D + " başarı", [0, 1]),
   (r"succeeds in " + en.D + "% to " + en.D + "%", [0, 1], "en")], at_least=5)
# correct
S("K02", "Number of runs", "results.json", runs,
  [r"Toplam " + tr.B + " koşu", (r"of " + en.B + " runs", [0], "en")], at_least=2)
S("K03", "Difference and cost", "results.json",
  lambda: [J("results.json", "difference"), J("results.json", "cost")],  # noqa: F405
  [r"fark " + tr.SD + r" puandır ve maliyet (\S+) işlemdir"])
S("K04", "Table of medians", "errors.csv", table,
  [r"\| " + tr.D + r"° \| " + tr.D + r" \|"], by_row=True, at_least=3)
# a copy is missing: 2 expected, 0 in the text
S("K05", "Runs without a solution", "log.txt", unsolved, [r"çözümsüz " + tr.D + " koşu"], at_least=2)
# true and false propositions
O("P01", "The error grows with noise", "errors.csv",
  lambda: (medians() == sorted(medians()), f"medians {medians()}"), [r"Medyan hata Tablo 1'de"])
O("P02", "A is better than B at every level", "errors.csv",
  lambda: (all(a < b for a, b in zip(medians(), medians("B"))), f"A {medians()}, B {medians('B')}"),
  [r"Sıralama her gürültü düzeyinde aynıdır"])
# the data file has no such value
S("K06", "Missing value in the data", "results.json", lambda: [J("results.json", "success.C")], [r"Eşik " + tr.D])
