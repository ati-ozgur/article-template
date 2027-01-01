# Article (Quarto project)

Write your article once in Markdown and render it in the format of the journal you
submit to: Elsevier, Springer, IEEE, Sage, or Word.
Changing journal is a single command; authors, affiliations and references are
written only once.

Run all commands on this page in the `article/` folder.
File paths on this page are relative to it, except those that start with `code/` or `.github/`.

This is a [Quarto project](https://quarto.org/docs/projects/quarto-projects.html).
Each target journal is a [project profile](https://quarto.org/docs/projects/profiles.html).

## Requirements

- [Quarto](https://quarto.org/docs/get-started/) (tested with 1.11.9)
- A LaTeX distribution for PDF output. The simplest is TinyTeX:
  `quarto install tinytex` (missing LaTeX packages are installed automatically).
- Python 3.10 or newer (used by the submission bundle script and the audit)
- Chrome or Chromium, only for Mermaid diagrams: Quarto uses it to turn them into images.
  Without one, run `quarto install chrome-headless-shell`.

## Rendering

```bash
cd article
quarto render                              # default profile: HTML, plain PDF and Word
quarto preview                             # live preview in HTML, needs no LaTeX
quarto preview --to pdf                    # live preview of the plain PDF
quarto render --profile elsevier           # one journal profile
quarto preview --profile elsevier          # live preview, renders again when you save
python3 scripts/preview.py --profile elsevier   # same, also watches tables, abstract, ...
```

`quarto preview` only watches the chapter files listed in `_quarto.yml`.
`scripts/preview.py` runs `quarto preview` and also renders again when the abstract, authors, tables, images, `.bib` files or `sections/_*.qmd` files change.
It passes all its arguments on to `quarto preview`.

| Profile            | Output                                        | Citation style (CSL)          |
|--------------------|-----------------------------------------------|-------------------------------|
| `elsevier`         | Elsevier journals (elsarticle)                | Elsevier numeric, with titles |
| `elsevier-crc`     | Elsevier CRC, e.g. Procedia (elsarticle + ecrc) | Elsevier numeric, with titles |
| `springer-nature`  | Springer Nature journals (sn-jnl)             | Springer basic, brackets      |
| `springer-svjour3` | Older Springer journals (svjour3)             | Springer basic, brackets      |
| `ieee`             | IEEE journals / conferences (IEEEtran)        | IEEE                          |
| `sage`             | Sage journals (sagej)                         | Sage Vancouver                |
| `docx`             | Word manuscript (`templates/word/reference.docx`) | IEEE                      |

Output goes to `_output/<profile>/` (git-ignored):

- `article.pdf` or `article.docx`, and for the default profile also `index.html` with one page per section.
  HTML numbers tables and figures per section ("Table 3.1"), PDF and Word through the whole article ("Table 2").
  To use another name, change `output-file:` in `_quarto.yml`, e.g. `article-short-name`.
  Write no extension, and keep the `article` prefix: the GitHub workflow and `.gitignore` look for `article*`.
- `submission/` and `<profile>-submission.zip`: everything a journal's submission
  system needs to compile the article: `article.tex`, the journal class and its
  companion files, images, and the `.bib` files if the `.tex` file reads them. Built by `scripts/bundle-submission.py`.

## Writing the article

| File / folder        | What goes in it                                                |
|----------------------|----------------------------------------------------------------|
| `_quarto.yml`        | Title, keywords and the ordered list of sections (`chapters:`) |
| `index.qmd`          | Introduction (Quarto books require this file name)             |
| `abstract.yml`       | Abstract (Markdown, indented under `abstract: \|`)             |
| `authors.yml`        | Authors and affiliations ([Quarto author schema](https://quarto.org/docs/journals/authors.html)) |
| `double-blind-authors.yml` | Unknown authors for double-blind review; `_quarto.yml` lists this file or `authors.yml` |
| `sections/*.qmd`     | One file per section (related works, methods, ...)             |
| `tables/_*.qmd`      | Tables as Markdown pipe tables, one file per table             |
| `images/`            | Figures                                                        |
| `references/*.bib`   | BibTeX references                                              |
| `data/`              | Small result files that the article cites, written by `code/`  |

The project is a [Quarto book](https://quarto.org/docs/books/) that is set up to render as a single article.
To add, remove or reorder sections, edit the `chapters:` list in `_quarto.yml`.
Each listed file must start with a `#` heading.
`sections/background.qmd` is on by default.
Turn it off for specialist journals, whose readers know your method, e.g. a journal about evolutionary computation for a genetic algorithm: put `#` before its line in the list.
Files starting with `_` are not listed there; another file includes them.

Large sections are split into one file per subsection: `sections/methods.qmd` includes the files in `sections/methods/`, and `sections/experimental-results.qmd` those in `sections/results/`.
To leave out a subsection, delete its `include` line and its file.
To add one, write a new file that starts with a `##` heading and include it.

#### Choosing the method

What belongs to one method only is in its own folder in `sections/methods/`, and a [profile](https://quarto.org/docs/projects/profiles.html) turns it on:

| Profile             | Method                                                        |
|---------------------|---------------------------------------------------------------|
| `genetic-algorithm` | Genetic algorithm (default)                                   |
| `machine-learning`  | Machine learning                                              |
| `optimization`      | Heuristics and exact methods                                  |
| `deep-learning`     | Adds the network architecture to `machine-learning`           |
| `scheduling`        | Adds a scheduling example to the advice, for any method       |

**Choose your method once:** put it first in the second list under `profile: group:` in `_quarto.yml`.
It is then used in every command.

To use another method, or an addition, name it in the command:

```bash
quarto preview --profile machine-learning
quarto preview --profile machine-learning,deep-learning
quarto render --profile elsevier,genetic-algorithm,scheduling
```

Two methods can be used together, e.g. `genetic-algorithm,machine-learning` for a genetic algorithm that tunes a neural network.

The files of a method are included in blocks such as `::: {.content-visible when-profile="machine-learning"}` in `sections/background.qmd`, `sections/problem-definition.qmd`, `sections/methods.qmd`, `sections/results/_experimental-setup.qmd` and `sections/results/_statistical-comparison.qmd`.
The methods that you do not use are hidden, so you can keep or delete their blocks and folders.

- **Include** a file with `{{< include /tables/_table-templates.qmd >}}`. Paths start with `/`
  (the project root), also for images: `![Caption](/images/figure.png){#fig-name}`.
- **Cite** with `[@key]`, see [References](#references) for the format of the keys; **cross-reference** with `@fig-name`, `@tbl-name`, `@sec-name`, `@eq-name`.
- **Tables** written as Markdown work in both PDF and Word.
  <https://www.tablesgenerator.com/markdown_tables> converts Excel/CSV data.
- **Wide or tall tables and figures** are shrunk to fit the page in PDF, see [Tables and figures that do not fit](#tables-and-figures-that-do-not-fit).
- **Statements at the end** are divs in `sections/_back-matter.qmd`, which `sections/conclusion.qmd` includes: `.credit` (author contributions), `.competing-interests`, `.data-availability`, `.acknowledgements` and `.funding`.
  Keep those that your journal asks for, in its order, and delete the others.
  `filters/back-matter.lua` adds the headings in the wording of Elsevier; other journals may want other titles.
  Sage has its own environments for competing interests, acknowledgements and funding.
- **Declaration of AI use** is a `::: {.ai-declaration}` div in the same file, on by default.
  Fill in the tools and the reasons from the first week, whenever you use a tool for something new, or delete it if no AI tool was used.
  The filter adds the heading that Elsevier journals ask for; other journals may want another title.
- **Appendices**: off by default, see [Adding an appendix](#adding-an-appendix).
- **Raw LaTeX** for one journal only:
  `::: {.content-visible when-profile="sage"}` ... `:::`.

### Writing advice

The section files and `abstract.yml` contain advice on what to write, in English and Turkish:

```markdown
::: {.advice-en}
Advice in English.
:::

::: {.advice-tr}
Türkçe öneri.
:::
```

- All profiles show the advice in boxes, also the journal profiles.
  Only the audit hides it.
- Choose the language with `advice-lang: en`, `tr` or `both` in `_quarto.yml`.
  It does not depend on the language of the article (`lang:`).
- Read the advice, write your text, then delete the advice in both languages.
  Nothing removes it for you: the article that you submit must not contain any advice.
- Rendering a journal profile lists the files and lines that still have advice.
  It also lists placeholders such as `[tool]` that are not filled in yet in `sections/_back-matter.qmd`.

### References

BibTeX keys follow the [JabRef](https://www.jabref.org/) citation key pattern `[auth][year][veryshorttitle]`: last name of the first author, year, and first significant word of the title.
For example, `Swales2014Create` is "Create a research space (CARS) model of research introductions" by Swales, 2014.

The pattern is saved in each `.bib` file in `references/`, so JabRef uses it when you generate keys there.
If you add a new `.bib` file, copy this line to its end:

```bibtex
@Comment{jabref-meta: keypatterndefault:[auth][year][veryshorttitle];}
```

If you change a key that is already cited, also change it in the text.

### Figures

- **Images** go in `images/`.
  PNG works in both PDF and Word output; Word may not show PDF figures.
- **PDF figures** are ignored by git, like all PDF files, because scripts normally create them.
  The GitHub workflow does not run these scripts, so it needs the figures in the repository.
  Add a PDF figure with `git add -f images/figure.pdf`.
- **Diagrams** can be written as text in a `{mermaid}` block, see the example in `sections/methods/genetic-algorithm/_background.qmd` and the [Quarto guide](https://quarto.org/docs/authoring/diagrams.html).
  Set the size with `%%| fig-width:` (in inches).

### Tables and figures that do not fit

In PDF output, `filters/fit-tables.lua` shrinks tables and figures that are wider than the text or taller than 80% of the page.
Those that already fit keep their size, and Word output is not affected.

- The filter applies only to tables and figures with a `#tbl-` or `#fig-` label.
- Tables are not split across pages.
  LaTeX may move them away from where you wrote them, so refer to them with `@tbl-name`.
- **Long tables**: a table longer than a page would become too small to read.
  Add the `.longtable` class to let it continue on the next page: `: Caption {#tbl-name .longtable}`.
- **Overlapping columns**: if any row of a Markdown table is longer than 72 characters in the source, its columns get fixed widths and the text wraps.
  This suits tables with long text, but in tables with many number columns the numbers can overlap.
  Shorten the rows, or write `columns: 500` in `_quarto.yml`: columns then get their natural width and the table is shrunk to fit.
  This setting affects all tables, so text in long cells no longer wraps.
- Tables with merged cells or a footer row are not changed.
- To turn it off, write `fit-tables: false` or `fit-figures: false` in `_quarto.yml`, or in `_quarto-<profile>.yml` for one journal.

### Double-blind review

1. In `_quarto.yml`, change `authors.yml` to `double-blind-authors.yml` under `metadata-files:`.
2. Check the text for sentences that show who you are: your own software, your institution, links to your repositories, "in our earlier work", acknowledgements, funding, author contributions and the data availability link.
   Cite your own papers in the third person.
3. Leave `running-head` (Sage) and `running-author` (Elsevier CRC) empty.
4. Render, then search the text and the properties of the PDF for your names:

   ```bash
   pdftotext _output/elsevier/article.pdf - | grep -i -E "surname|institution|software"
   pdfinfo _output/elsevier/article.pdf | grep Author
   grep -rliE "surname|institution|software" _output/elsevier/submission
   ```

5. Tell the editor in the cover letter what you left out and why.

After acceptance, change the file back to `authors.yml` and put back everything you left out.
Keep a list of these places while you remove them.

### Adding an appendix

1. Write the appendix in `sections/appendices.qmd`, with a title as its `#` heading.
2. In `_quarto.yml`, uncomment `appendices:` and its file.
   It comes after the `chapters:` list, not inside it:

   ```yaml
   book:
     chapters:
       # ... all sections ...
       - sections/references.qmd
     appendices:
       - sections/appendices.qmd
   ```

3. Refer to its tables in the text, e.g. "`@tbl-name` in the appendix".
   Avoid `@sec-appendix`: with Elsevier it prints "Section Appendix A".

The appendix appears after the references and is numbered with a letter.
With Elsevier its tables are numbered "Table A.1", which the LaTeX block at the top of `sections/appendices.qmd` takes care of.
In the other formats the table numbers continue from the article.
To keep a table below the heading of the appendix, add `tbl-pos="h!"` to its label: `{#tbl-name tbl-pos="h!"}`.

For several appendices, write each one in its own file and list the files under `appendices:`.
With two `#` headings in one file, Word calls both of them "Appendix A".
Copy the LaTeX block to each new file and change the `A` in `\theHtable` to `B`, `C` and so on.

### Articles in Turkish

Write `lang: tr` in `_quarto.yml`.
Quarto then prints "Tablo", "Şekil" and "Bölüm", and `filters/turkish-suffix.lua` corrects the case suffixes after cross-references.

The right suffix depends on how the number is read: "Tablo 4'teki", but "Tablo 6'daki" and "Tablo 7'deki".
Write any spelling of the suffix, e.g. `@tbl-name'deki` or `Tablo [-@tbl-name]'deki`.
The filter keeps the case and changes the spelling to match the printed number, also when tables or sections move.

- Supported suffixes: `'de`, `'deki`, `'dedir`, `'den`, `'in`, `'e`, `'i`, `'le` and all their spellings (`'ta`, `'nın`, `'ya`, `'yla`, ...).
- Other suffixes, e.g. `'ünde`, are kept as typed and the render prints a warning.
- Roman numerals (IEEE) and letters ("Ek A'da") work too.
  A lone I, V or X is read as a number.
- Only suffixes directly after a cross-reference are changed, not those after citations or numbers you typed yourself.
- The readings of numbers and letters are in `filters/turkish-suffix-words.json`.
- After changing the filter, run `python3 tests/turkish-suffix/run.py`.

## Checking numbers against the data

A result often appears several times: in the abstract, the results, the discussion and the conclusion.
`scripts/audit/` checks that every copy still equals the value in `data/`.
It is optional: without claims it only lists the numbers in the article.
The template has three example claims about the example results of `code/run_experiment.py`.

```bash
python3 scripts/audit/audit.py            # check, and write scripts/audit/out/
python3 scripts/audit/audit.py --strict   # also fail on numbers without a source
python3 scripts/audit/audit.py --method machine-learning,deep-learning   # if it is not the default method
```

The article is rendered to Word first, so section and table numbers are Quarto's own.
Every problem is reported with the source file and line, e.g. `K01: MISMATCH: sections/results.qmd:5 (section 2) text '98,0', data 99.04`.

**Files you edit**

| File                    | What goes in it                                              |
|-------------------------|--------------------------------------------------------------|
| `data/`                 | Results of your experiments (JSON, CSV or text)              |
| `scripts/audit/sources.py` | Functions that read values from `data/`                      |
| `scripts/audit/claims.py`  | What the article says about these values, and constants      |

**Adding a claim**

```python
# sources.py
def medians():
    return C("errors.csv", "median")             # also: J() for JSON, V() and VA() for text files

# claims.py
S("K01", "Median error at three noise levels", "errors.csv", medians,
  [(r"median error of " + en.D + ", " + en.D + " and " + en.D + " m", [0, 1, 2]),
   (r"at 1 degree the median is " + en.D + " m", [2])],
  at_least=3)                                    # number of copies in the article

O("P01", "The error grows with noise", "errors.csv",
  lambda: (medians() == sorted(medians()), f"medians {medians()}"),
  [r"error increases with noise"])
```

- `S` checks numbers, `O` checks a statement without a number.
- Write the text around the number in the pattern, not the number itself.
  An old value is then found and reported.
- `[0, 1, 2]` says which value of `medians()` each number must equal.
  Rounding is allowed: `11.36` matches 11.3609.
- Use `tr.D` for `12,5` and `en.D` for `12.5`.
  `SD` also accepts a sign and `B` accepts `12 765`.
- `at_least` makes the claim fail when a copy is reworded or deleted, so that text and claims change together.
- Set `RESULT_FILES` in `claims.py` to your result files, without raw data.

**Results**

| Message         | Meaning                                                                 |
|-----------------|-------------------------------------------------------------------------|
| `MISMATCH`      | A number in the text differs from the data                              |
| `NOT FOUND`     | Fewer copies than `at_least`: the text was reworded or deleted          |
| `FALSE`         | The data does not support a statement                                   |
| `DATA ERROR`    | The value is not in the data file                                       |
| `CLAIM ERROR`   | A mistake in the claim itself                                           |
| `NO SOURCE`     | No claim covers this number and it is not in a result file              |
| `looks like data` | No claim covers this number, but a result file contains an equal one  |

Fix a failing claim in the text or in the pattern; do not raise `tol` or lower `at_least` without a reason.
Commit `scripts/audit/out/`: the diff then shows which claims changed.
After changing the audit itself, run `python3 tests/audit/run.py`.

The audit does not check numbers inside images, and it reads the Word version: letters or Roman numerals that a journal class uses for sections and tables are not seen.

## Journal settings

Each profile lives in `_quarto-<profile>.yml`. Things you will typically change there:

- `_quarto-elsevier.yml`: `journal:` name, `formatting` (preprint / review /
  doubleblind), `model` (1p / 3p / 5p). See the
  [extension options](https://github.com/quarto-journals/elsevier#options).
- `_quarto-elsevier-crc.yml`: `crc:` journal id, name, volume, running author,
  conference heading, copyright line.
  Elsevier's logos are not part of the template, so the title page is rendered without them.
  If you may use them, copy `elsevier-logo-3p.pdf` and `SDlogo-3p.pdf` from Elsevier's CRC template to `_extensions/elsevier-crc/`.
- `_quarto-ieee.yml`, `_quarto-springer-nature.yml`, `_quarto-springer-svjour3.yml`,
  `_quarto-sage.yml`: `classoption` of the journal class (e.g. IEEE `journal`,
  sn-jnl `sn-mathphys-num`, svjour3 `twocolumn`); Sage also has `sage:` running
  head and volume year.
- `csl:` the citation style. Find a journal's style at <https://www.zotero.org/styles>
  and put the `.csl` file in `csl/`.

Shared settings are in `_quarto.yml`. Line numbers and double spacing are on for
all LaTeX profiles; turn them off with `linenumbers: false` / `doublespacing: false`.

Always check your journal's latest author guidelines. If the publisher updates its
LaTeX class, replace the `.cls` file in `_extensions/<journal>/`.

### How it works

- `_extensions/quarto-journals/elsevier/`: the official
  [Elsevier extension](https://github.com/quarto-journals/elsevier).
- `_extensions/elsevier-crc/`, `ieee/`, `springer-nature/`, `springer-svjour3/`,
  `sage/`: local extensions with the journal class and template partials that map
  `authors.yml` to each class's author and affiliation commands.
- `filters/manuscript-options.lua`: line numbers, double spacing, and a fix that
  makes CSL citations work with classes that load natbib.

- `filters/back-matter.lua`: headings of the statements at the end (author contributions, competing interests, data availability, acknowledgements, funding, AI use) for each journal.
- `filters/advice.lua`: shows the writing advice in boxes, in the chosen language.
- `filters/html-first-page.lua`: HTML has one page per section; authors, abstract and keywords stay on the first page only.
- `filters/fit-tables.lua`: shrinks tables and figures that do not fit, in PDF only.
- `filters/turkish-suffix.lua`: Turkish case suffixes after cross-references, only with `lang: tr`.
  In PDF only LaTeX knows the numbers, so the filter writes a `\trsuffix` command that picks the suffix while compiling.
- `filters/book-as-article.lua`: removes the LaTeX that Quarto adds for books, which would replace the journal's running heads and change spacing.
- Book settings in `_quarto.yml` that keep the output an article: `top-level-division: section` (journal classes have no `\chapter`), `toc: false`, `crossref: chapters: false` ("Table 1" instead of "Table 2.1") and `papersize: ""` (the journal class decides).
- `sections/_back-matter.qmd` is included by `sections/conclusion.qmd` instead of being listed in `chapters:`, because a listed file without its own `#` heading gets an empty numbered heading.

### Website with all methods

`scripts/build-site.py` builds a website that shows the article with its advice, once for each method, and a start page:

```bash
python3 scripts/build-site.py                 # English and Turkish; --lang en for one language
python3 -m http.server -d _output/site        # then open http://localhost:8000
```

It is for the template, not for your article, and needs no LaTeX.
`.github/workflows/website.yml` publishes it at <https://ati-ozgur.github.io/article-template/> after each push to `main`.
It runs only in the template repository, so your own article is never published; you can delete this workflow.
To add a method, add it to `METHODS` in the script and in `scripts/imrad_figures.py`.

The website also has the pages of `docs/`, e.g. `docs/imrad.en.md` and `docs/imrad.tr.md`.
The IMRaD figures take the section names from the `.qmd` files.
After you add or rename a section, run `python3 scripts/imrad_figures.py` to update the copies in `docs/imrad/` that the main README shows.

### Adding a journal

1. Create an extension in `_extensions/<name>/` with an `_extension.yml`, the class
   file and `partials/title.tex` / `partials/before-body.tex` (copy one of the
   existing ones, e.g. `_extensions/sage/`).
2. Create `_quarto-<name>.yml` with `format: <name>-pdf:` and a `csl:`.
3. Add `<name>` to the first list under `profile: group:` in `_quarto.yml`.
   Without this, the settings of the default profile are used too.
4. Add `<name>` to the profile list in `.github/workflows/render.yml`.

## GitHub Actions

*Actions → Render article → Run workflow*, pick a profile.
Leave the method empty to use the default method of `_quarto.yml`. The workflow renders only
that profile and uploads an artifact `<profile>-<commit>` with the PDF/DOCX and the
submission zip. It then checks the numbers in the text; the run fails if a claim fails, but the files are still uploaded. When you fork the repository you can render your article on GitHub
without installing anything.

## Customizing Word output

`quarto render --profile docx` uses `templates/word/reference.docx` for all Word styling.
By default it has Times New Roman 12 pt, double-spaced body text and abstract
(tables, tight lists, captions and references stay single spaced), A4 pages and
continuous line numbers.

**Remove line numbers**

- In Word: open `templates/word/reference.docx`, *Layout → Line Numbers → None*, save.
- Or: delete the `<w:lnNumType .../>` line from `SECTPR` in
  `templates/word/make-reference-docx.py` and run
  `python3 templates/word/make-reference-docx.py`.

**Remove double spacing**

- In Word: open `templates/word/reference.docx`, modify the *Body Text* and *Abstract*
  styles (*Format → Paragraph → Line spacing: Single*), save.
- Or: change `w:line="480"` to `w:line="240"` in `DOUBLE` in
  `templates/word/make-reference-docx.py` and re-run it.

**Use a journal's own Word template**

Copy `_quarto-docx.yml` to `_quarto-docx-<journal>.yml`, set `reference-doc:` to the
journal's `.docx` template and `csl:` to its citation style
(<https://www.zotero.org/styles>), then `quarto render --profile docx-<journal>`.
Quarto takes only the styles (and page setup) from the template, so the journal's
template should use Word's built-in style names (Title, Heading 1, Body Text, ...).
To render it on GitHub, also add `docx-<journal>` to the profile list in
`.github/workflows/render.yml`.
