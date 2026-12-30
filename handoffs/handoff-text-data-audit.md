# Handoff: auditing the article text against the data

Written 2026-12-30 in the KHO-YL-GA-Geri-Kestirim article repository, for the main Quarto article template project.
It describes the audit used there (`code/metin_denetimi.py`, `code/iddialar.py`, `code/makale_metni.py`, about 1 600 lines with the claims), what worked, what did not, and how to build it into the template.
Companion handoff: `notes/handoff-turkish-suffix-filter.md`.

## Why

Quarto numbers sections, tables and figures, resolves cross-references and warns about broken ones.
It does not know whether "%94,5–99,0" in the abstract is still the value in `data/sonuclar.txt` after an experiment was rerun, or whether the same value was also updated in the introduction, discussion and conclusion.
In this article a result typically appears 3–7 times (abstracts in two languages, contributions, results, discussion, conclusion, table notes).
The audit makes every such number traceable to a data file and fails when any copy disagrees.

Inline code (`` `{python} x` ``) would remove the problem at the source, but was not used: the source becomes hard to read for co-authors, every number needs formatting code (decimal comma, ranges, rounding), each render needs a Python kernel and the data, and qualitative claims ("the ranking is the same at every noise level") are still not covered.
The template can offer both; the audit is the one that works with plain prose.

## The three parts

### 1. The text the reader sees

`makale_metni.py` joins the abstracts and body (following `{{< include >}}`), resolves `[-@sec-x]`, `[-@tbl-x]`, `[-@fig-x]` to numbers, and keeps for each line its source file and line number.
Patterns are therefore written against "Tablo 6", "bölüm 3.4", as printed.
An unknown label raises `KeyError`, so a broken reference cannot pass silently.

Appendices: they are numbered with the same counters (as Quarto does in HTML), but only those listed in `DENETLENEN_EKLER` are added to the audited text.
This was needed when results moved from the body to an appendix: the claims there must still be checked.

**Change for the template:** do not reimplement Quarto's numbering.
It is duplicated logic (about 40 lines), it broke twice while appendices were added, and it can disagree with the real output (e.g. appendices are letters in PDF).
Instead render the document to text (`quarto render --to gfm`, or strip the HTML) and audit that.
Keep the source location by searching each match's surrounding text back in the `.qmd` files (exact match on a short window is enough in practice); report "file:line" when found, the output line otherwise.
Cost: a render before each audit (minutes, not seconds). Allow a cached render to be reused when the sources have not changed.

Whitespace: the text is split into tokens and joined with single spaces, with an offset → line map, so patterns do not depend on line breaks (one sentence per line is the house style, but tables and lists break lines differently).
LaTeX bits that appear in numbers are normalised (`{,}`, `\,`).

### 2. The claim registry (`iddialar.py`)

Every claim is one Python call; the file is the list of everything the article asserts about the data.

```python
# K46 as in this article (shortened)
S("K46", "Operator selection: setups A and B, difference, cost increase", "pyevolve_karsilastirma.txt", _operator,
  [(r"Ana kümede A %" + D + "–" + D + ", B %" + D + "–" + D + r" başarı vermiştir", [0, 1, 2, 3]),
   (r"hesap sayısı (?:aynı kümelerde )?A'nınkinden %(\d+)–(\d+) fazladır", [14, 15]),
   (r"(?:mutasyonla|mutasyonuyla) başarı %" + D + "–" + D, [0, 1])],
  en_az=6, tol=lambda x: 0.5 if x > 15 else 0)

# illustrative proposition (not a claim in this article)
O("P99", "Ranking TRF, DE, GA at every noise level", "sonuclar.txt", _siralama_ayni,
  [r"sıralama (?:incelenen )?(?:bütün|her) gürültü düzey"])
```

- `S(id, description, data file, source, patterns, en_az=, tol=, sirali=)`: numeric claim.
  - `source` is a function that reads the data file and returns a list of values; it raises `LookupError` if its own pattern no longer matches (data format changed).
  - Each text pattern is `(regex, [i, j, …])`: group k of the match is compared with `source()[index k]`.
  - **Patterns describe the context, not the number.** `Ana kümede A %(\d+,\d)–…` matches whatever number is written there, so a stale copy is found and reported as UYUMSUZ (mismatch) instead of being silently ignored.
  - `en_az`: the minimum number of matches. If a copy is reworded so the pattern no longer finds it, the claim fails with BULUNAMADI (not found). This forces the registry and the text to change together; it is the most useful rule in practice. When a sentence is deliberately deleted, lower `en_az` in the same commit.
  - `tol`: extra tolerance beyond rounding (for "about", or values that vary slightly between machines). Rounding tolerance is automatic: half a unit of the last printed decimal (`11,36` → ±0,005).
  - `sirali=True`: the n-th match is compared with row n of the source (table rows).
- `O(id, description, data file, condition, patterns)`: proposition. `condition()` returns `(bool, explanation)` computed from the data; the patterns only locate the sentence. Fails with YANLIŞ (false) or BULUNAMADI.
- Pattern pieces for Turkish number formats: `D` = `12,5`, `SD` = signed with `−` (U+2212) or `+`, `B` = `12 765` (thin or normal space as thousands separator), `E` = English decimal point (for the English abstract), `F` = number in a data file.
- Helpers: `V(file, regex)` first match as floats, `VA(file, regex)` all matches; small source functions per data block (e.g. `KB()` reads one section of `sonuclar.txt`).
- `SABITLER`: design constants (100 positions, 3 repeats, 1 m threshold, budgets…), used by the number scan below.
- An exception inside one claim marks only that claim (KAYIT HATASI) and the rest still run.

Organise the registry by article section (one comment banner per section) and keep claim ids stable; the ids appear in the output table and in commit messages.

### 3. The number scan

After the claims, every remaining number in the text is classified:
- **sabit**: in `SABITLER`;
- **veride-benzeri** ("looks like data"): equal, after rounding, to some number in a data file (also ×100, /100, ×1000 for percentages and units). Weak: it may come from the wrong row;
- **KAYNAKSIZ** ("no source"): neither. Must be explained: add a claim, add a constant, or fix the text.

Skipped: numbers already covered by claims, section/table/figure numbers, citation years in the history sections, code spans, URLs, point names like N3, coordinate pairs.
The goal is not zero "veride-benzeri" but zero KAYNAKSIZ, and a short, reviewed "veride-benzeri" list (31 in this article).

## Outputs and workflow

- `code/denetim/iddia_tablosu.md`: one row per claim: description, data file, every place it occurs ("section (file:line, …)"), status. Committed, so a diff shows which claims moved or changed.
- `code/denetim/sayi_denetimi.txt`: the uncovered numbers with context.
- Console: `iddia: 88, sorunlu: 0`, then each problem with its claim id and location. Exit code 1 if any claim fails.
- `python metin_denetimi.py old.md` audits a single old version without writing outputs (useful for comparing drafts).

Rules that kept it reliable:
- Run it after every text edit and after every data rebuild; commit only with 0 problems.
- When the data are regenerated, first check that the data files are byte-identical or explain the diff, then run the audit.
- A failing claim is fixed in the text **or** in the pattern, never by loosening `tol` or `en_az` without a reason in the commit message.
- New results go into the registry when they enter the text, not later.

## Lessons from this article

- Most failures were not wrong numbers but rewording: a pattern stopped matching after a terminology change ("maliyet" → "hesap sayısı" broke four claims). That is the intended behaviour, but keep patterns tolerant of small variations (`(?:aynı kümelerde )?`, alternations) where the wording is likely to change.
- Moving text between body and appendix must not drop claims: the appendix had to become part of the audited text.
- Parsing human-oriented `.txt` result files with regexes works but is the most fragile part. For the template: have the experiment code also write the key results as JSON (or one small CSV per table) and let source functions read those.
- Turkish typography matters: decimal comma, `−` vs `-`, thin spaces in thousands, `%` before the number, ranges with en dash `–`. The English abstract needs its own patterns (`E`).
- Case suffixes after cross-references are not checked by the audit; see the suffix-filter handoff.
- Patterns of similar sentences collide: when a new section reuses the wording of another ("Ortalama hesap sayısı GA'da …, DE'de …, TRF'de …"), the older claim matches the new sentence and reports a mismatch. This is useful (it shows the collision) but each fix needs a guard (a lookbehind or a distinguishing word in the text).
- In a single long registry, helper functions get the same name twice; Python silently keeps the later one, so a claim that calls the helper by name reads the wrong data. The audit now refuses a registry with duplicate top-level function names or duplicate claim IDs; do the same in the template, or give each table its own module.
- Two versions of one article (long and short) need separate claim registries but the same data readers. Here the registry was split: `iddia_kaynaklari.py` holds every data-reading function and the pattern pieces; each version's file (`iddialar.py`, `iddialar_kisa.py`) holds only `S()`/`O()` registrations and `SABITLER`, built with `kayit_defteri()`. The audit refuses a function defined in a claims file, because it can silently shadow a shared helper (tested: an injected `_med` also broke a second claim). The split was done mechanically with `ast` and gave the same audit result as before. For the template: design the registry this way from the start.

## Suggested structure for the template

```
code/audit/
  text.py        # render with Quarto, extract plain text, map matches back to file:line
  registry.py    # S, O, pattern pieces (per language: tr, en), helpers V/VA/json readers
  audit.py       # run claims, number scan, write outputs, exit code
  claims.py      # per article: the claims and SABITLER (the only file authors edit)
code/audit/out/  # iddia_tablosu.md, sayi_denetimi.txt
```

- Language settings (decimal separator, thousands separator, minus sign, words for "Table"/"Section") come from `lang` in `_quarto.yml`.
- A CI step in the render workflow runs the audit and fails the build on problems.
- An empty `claims.py` must work (the scan then lists every number as KAYNAKSIZ, which is a useful first view of a new article).
- Tests: a tiny article + data folder with one correct claim, one stale copy, one missing copy, one false proposition, one unexplained number; expected outputs checked in.

## Done when

- A new article from the template can run the audit with no claims and get the number scan.
- Changing one value in a data file makes every copy of that number in the text fail, with file:line for each.
- Rewording a sentence so its pattern no longer matches makes the claim fail (BULUNAMADI).
- The audit reads Quarto's rendered text, so section, table and appendix numbers are exactly the printed ones.
