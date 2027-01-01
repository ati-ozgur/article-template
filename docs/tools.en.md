# Tools

**These free tools help you with references, tables and diagrams.**

| Tool                                                          | What it is for                                | Where the result goes     |
|---------------------------------------------------------------|-----------------------------------------------|---------------------------|
| [JabRef](https://www.jabref.org/)                             | Collect, check and organize references        | `article/references/`     |
| [Tables Generator](https://www.tablesgenerator.com/latex_tables) | Make tables from Excel or CSV data         | `article/tables/`         |
| [Mermaid](https://mermaid.js.org/)                            | Draw diagrams by writing text                 | In the section file       |

## JabRef: references

JabRef is a program for your computer that edits BibTeX files (`.bib`), the files with your references.

1. Install it from [jabref.org](https://www.jabref.org/).
2. Open a file in `article/references/`, e.g. `references.bib`.
3. Copy the DOI of an article and paste it into the list: JabRef [fills in the entry](https://docs.jabref.org/collect/add-entry-using-an-id).
4. Compare the entry with the web page of the article: authors, title, journal and year.
5. Generate the citation key.
   The files of this template already contain the pattern, so the key looks like `Swales2014Create`: author, year and first important word of the title.
6. Cite it in the text with `[@Swales2014Create]`.

**Before you submit**, use *Quality → Check integrity* and *Quality → Find duplicates*.

If you add a new `.bib` file, also add it to the list under `bibliography:` in `article/_quarto.yml`.

## Tables Generator: tables

[Tables Generator](https://www.tablesgenerator.com/latex_tables) is a web page that turns data from Excel or a CSV file into the text of a table.
Choose the format that you need:

- **[Markdown](https://www.tablesgenerator.com/markdown_tables)** for the article in this template.
  Markdown tables work in both PDF and Word output.
- **[LaTeX](https://www.tablesgenerator.com/latex_tables)** if you write directly in the LaTeX template of a journal.
  LaTeX tables do not appear in Word output.

Put each table in its own file in `article/tables/`, and add a caption and a label below it:

```text
| Algorithm         | Median | Best |
|:------------------|-------:|-----:|
| Genetic algorithm |     12 |   10 |
| Greedy algorithm  |     15 |   15 |

: Results of both algorithms {#tbl-results}
```

Refer to it in the text with `@tbl-results`.
The [Quarto guide for tables](https://quarto.org/docs/authoring/tables.html) explains more.

Do not copy the numbers of your results by hand: let your program write the table, as `code/run_experiment.py` does.

## Mermaid: diagrams

With [Mermaid](https://mermaid.js.org/) you write a diagram as text, and it is drawn for you.
You can change it quickly, and git shows what changed.

This text:

```text
flowchart LR
  A([Start]) --> B[Create solutions]
  B --> C{Good enough?}
  C -- No --> B
  C -- Yes --> D([Stop])
```

gives this diagram:

```mermaid
flowchart LR
  A([Start]) --> B[Create solutions]
  B --> C{Good enough?}
  C -- No --> B
  C -- Yes --> D([Stop])
```

1. Try your diagram in the [Mermaid Live Editor](https://mermaid.live), which shows the result while you write.
2. Copy the text into a `{mermaid}` block of your section file, with a label and a caption.
   See the example in `article/sections/methods/genetic-algorithm/_background.qmd`.
3. Refer to it in the text, e.g. with `@fig-ga-flow`.

More help: [flowcharts in Mermaid](https://mermaid.js.org/syntax/flowchart.html) and [diagrams in Quarto](https://quarto.org/docs/authoring/diagrams.html).
For PDF and Word output, Quarto needs Chrome or Chromium on your computer to draw the diagrams.

## Related guides

- [Journal finders](journal-finder.en.md): find journals for your article.
- [Journal profiling](journal-profiling.en.md): check whether a journal fits, and collect its rules.
