# Handoff: Turkish case suffixes after Quarto cross-references

Written 2026-12-30 in the KHO-YL-GA-Geri-Kestirim article repository, for the main Quarto template project.
Goal: a Lua filter, used when `lang: tr`, that makes the case suffix after a cross-reference agree with the number Quarto (or LaTeX) puts there.

## The problem

In Turkish the suffix after a number depends on how the number is **read aloud**:

| Source | Rendered | Correct | Why |
|---|---|---|---|
| `Tablo [-@tbl-tarama-ozeti]'ndeki` | Tablo 4'ndeki | Tablo 4'teki | dört: ends in hard *t*, front vowel |
| `Tablo [-@tbl-daire-uzakligi]'in` | Tablo 6'in | Tablo 6'nın | altı: ends in a vowel, back vowel *ı* |
| `Tablo [-@tbl-y-bantlari]'daki` | Tablo 7'daki | Tablo 7'deki | yedi: front vowel |
| `bölüm [-@sec-genelleme]'deki` | bölüm 4.5'deki | bölüm 4.5'teki | beş: hard *ş* |
| `Şekil [-@fig-cozucu-akislari]'nde` | Şekil 7'nde | Şekil 7'de | yedi |

Quarto fills in the number, but the suffix is plain text the author typed for the number at that time.
When sections, tables or figures move, the numbers change and the suffixes go wrong silently.
All five rows above broke this way in one restructuring (moving three results sections to an appendix).

A second problem: in this project appendices are numbered **8, 9, …** in HTML (continuing the section counter) and **A, B, …** in PDF.
`Ek [-@sec-ek-ga]'dadır` is right for "Ek A" (a → 'dadır) and wrong for "Ek 8" (sekiz → 'dedir).
No hand-written suffix can be right in both outputs, so this needs the filter, not just an audit.

## What the filter must do

1. Find every resolved cross-reference that is directly followed by an apostrophe and a suffix (`'` or `’`, then letters).
2. Read the suffix as a grammatical form (case, plus optional `ki` or copula), ignoring which harmony variant the author typed.
3. Rebuild the suffix from the number actually shown.
4. Leave everything else alone. If a suffix cannot be parsed, keep it and print a warning with the label and the text.

Authors keep writing natural Turkish (`[-@tbl-x]'deki`), so the source reads correctly without the filter and old articles need no changes.

## Where the number is known (verify first)

| Format | Who writes the number | Consequence |
|---|---|---|
| HTML, docx, Typst (probably) | Quarto's Lua crossref filters | A filter at `at: post-quarto` sees the number as text: rewrite the next `Str` directly. |
| LaTeX / PDF | LaTeX, via `\ref{tbl-x}` (expected; **not yet verified**) | Lua does not know the number. Emit a macro and let LaTeX choose the suffix (below). |

**First task:** render a small test document with `--to latex` and look at how `[-@tbl-x]'deki` and `[-@sec-x]'te` appear in the `.tex` (`\ref{…}` or a literal number; is the apostrophe a separate `Str`?).
Also dump the AST at the `post-quarto` stage for HTML (`quarto.utils.dump` or a `pandoc.write(doc, "native")` in the filter) to see the exact inline sequence: probably `Link [Str "4"]` then `Str "’teki"`, but it may differ for `@tbl-x` (prefix included: `Tablo 4`) and for sections.
(The machine where this was written could not render LaTeX: Quarto asked for `quarto install chrome-headless-shell` because of Mermaid diagrams.)

### LaTeX approach (if the number really comes from `\ref`)

The filter replaces the reference and its suffix with a macro, e.g. `\trek{tbl-x}{LOC}{ki}`.
The macro gets the number expandably with the `refcount` package (`\getrefnumber{tbl-x}`), takes the last component (after the last `.`), and maps it to the suffix with the same table as the Lua code (an `expl3` `\str_case:nn` on the final component is enough: the cases are the digits 0–9 handled via the last non-zero group, and the letters A–Z).
Needs two LaTeX runs, which Quarto already does. Until the label is defined (`??`), print the suffix as the author wrote it.
Alternative: compute the numbers in Lua by repeating LaTeX's numbering. Not recommended: appendix letters, `\appendix`, and journal classes make it fragile.

## Suffix grammar

Archiphonemes: `A` = e/a, `I` = i/ı/u/ü, `D` = d/t (t after a hard consonant), `(n)`/`(y)` = buffer letter after a vowel.

| Form | Pattern | Examples (after consonant / after vowel) |
|---|---|---|
| Locative | `DA` | 4'te, 10'da / 7'de, 6'da |
| Locative + ki | `DAki` (ki never changes) | 4'teki, 10'daki / 7'deki |
| Locative + copula | `DADIr` | 4'tedir, 10'dadır / 7'dedir, 6'dadır |
| Ablative | `DAn` | 4'ten, 10'dan / 7'den |
| Genitive | `(n)In` | 4'ün, 10'un, 8'in / 7'nin, 6'nın, 2'nin |
| Dative | `(y)A` | 4'e, 10'a / 7'ye, 6'ya |
| Accusative | `(y)I` | 4'ü, 10'u / 7'yi, 6'yı |
| Instrumental | `(y)lA` | 4'le, 10'la / 7'yle, 6'yla |

Parse by matching the typed suffix against all harmony variants of each form (longest match first: `DADIr` before `DA`, `DAki` before `DA`).
Forms not in this table (possessive `'sinde`, `'ünde`, plural `'ler`, `'e kadar` is fine since only `'e` is attached) should produce a warning, not a guess.
Copula after ablative/genitive, `'dekiler`, etc. can be added later from the same pieces.

Rules for building the suffix from the final word of the number:
- Last vowel front (e, i, ö, ü) → `A` = e; back (a, ı, o, u) → `A` = a.
- `I`: after e/i → i; a/ı → ı; o/u → u; ö/ü → ü.
- `D` = t if the word ends in f, s, t, k, ç, ş, h, p; otherwise d.
- Buffer `(n)`, `(y)` only if the word ends in a vowel.
- Copula vowel harmonises with the vowel just before it (`dedir`, `dadır`, `tedir`, `tadır`).

## Number → final word

Use the **last component** of the displayed label (`4.5` → `5`, `A.1` → `1`, `A` → `A`, `12` → `12`).

For an integer, the word that decides is the last non-zero group:
- last digit 1–9: bir, iki, üç, dört, beş, altı, yedi, sekiz, dokuz;
- ends in 0, tens digit non-zero: on, yirmi, otuz, kırk, elli, altmış, yetmiş, seksen, doksan;
- ends in 00: yüz; ends in 000: bin (enough for articles).

| Digit | Word | Loc | Gen | Dat |
|---|---|---|---|---|
| 1 | bir | de | in | e |
| 2 | iki | de | nin | ye |
| 3 | üç | te | ün | e |
| 4 | dört | te | ün | e |
| 5 | beş | te | in | e |
| 6 | altı | da | nın | ya |
| 7 | yedi | de | nin | ye |
| 8 | sekiz | de | in | e |
| 9 | dokuz | da | un | a |
| 10 | on | da | un | a |
| 20 | yirmi | de | nin | ye |
| 30 | otuz | da | un | a |
| 40 | kırk | ta | ın | a |
| 50 | elli | de | nin | ye |
| 60 | altmış | ta | ın | a |
| 70 | yetmiş | te | in | e |
| 80 | seksen | de | in | e |
| 90 | doksan | da | ın | a |
| 100 | yüz | de | ün | e |

Letters are read by their Turkish names: a, be, ce, çe, de, e, fe, ge, he, ı, i, je, ke, le, me, ne, o, ö, pe, re, se, şe, te, u, ü, ve, ye, ze (so `Ek A'da`, `Ek B'de`, `Ek C'nin`, `Ek A'nın`).
Keep the word table in one data file (JSON or a Lua table) so a Python audit can load the same data.

## Edge cases to test

- `[-@tbl-a]` and `@tbl-a` (with the prefix "Tablo") both followed by a suffix.
- Ranges and lists: `Tablo [-@tbl-a]–[-@tbl-b]'deki`, `[-@tbl-a] ve [-@tbl-b]'deki`: only the last reference carries the suffix; it must agree with the last number.
- Straight `'` and typographic `’` (smart quotes are on by default); keep the apostrophe the author used.
- Punctuation after the suffix in the same `Str`: `’deki).`, `’te;`.
- Section numbers with several levels (`3.6.1'deki` → `bir` → `'deki`), appendix subsections `A.3.3`.
- Unresolved references (`?@tbl-x`): leave untouched.
- Citations (`[@Smith2020]'de`) are not cross-references: leave untouched.
- Only run when `lang` starts with `tr`.

Test document: tables and figures numbered 1–20, 30, 40, 60, 100 (generate them in a loop), sections to depth 3, two appendices.
Expected output as a checked-in text file; one test per format (html, latex, docx).

## Relation to the audit in the article repository

`code/makale_metni.py` (article repo) assembles the article text and resolves `[-@…]` to numbers itself, with the same counters as Quarto (appendices numeric).
`code/metin_denetimi.py` then checks numbers in that text against the data.
Once the filter exists:
- the audit should apply the same suffix normalisation (load the shared word table) or ignore suffixes after references;
- an audit check "suffix agrees with number" becomes a test of the filter rather than of the author;
- `makale_metni.py` should letter the appendices (A, B, …) like the PDF if suffixes after `Ek` are checked there.

## Done when

- The five examples in "The problem" render correctly in HTML and PDF without touching the source.
- `Ek [-@sec-ek-ga]'dadır` renders as "Ek 8'dedir" in HTML and "Ek A'dadır" in PDF.
- Unparsable suffixes give a warning with file/label, and the render still succeeds.
