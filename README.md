# Journal article template

A GitHub template for a research article: the text, the code behind it, and the letters to the journal.
The article is written once in Markdown with [Quarto](https://quarto.org/) and rendered in the format of the journal you submit to: Elsevier, Springer, IEEE, Sage, or Word.

See the template with advice for every section on the website: <https://ati-ozgur.github.io/article-template/>.

## What is a scientific article?

A scientific article is a tiny addition to what humanity knows.
[What is a scientific article?](docs/scientific-article.en.md) explains this with pictures and compares an article with a master's thesis and a PhD, also [in Turkish](docs/scientific-article.tr.md).

## Choosing a journal

[Journal finders](docs/journal-finder.en.md) of Elsevier, Springer, IEEE and Wiley suggest journals for your article, also [in Turkish](docs/journal-finder.tr.md).
[Journal profiling](docs/journal-profiling.en.md) helps you to check whether a journal fits your article and to collect its rules, also [in Turkish](docs/journal-profiling.tr.md).

## Structure of the article

The article follows IMRaD (also written [IMRAD](https://en.wikipedia.org/wiki/IMRAD)): Introduction, Methods, Results and Discussion.

![IMRaD as an hourglass: the introduction goes from broad to narrow, methods and results are narrow, the discussion goes from narrow to broad](docs/imrad/hourglass.en.svg)

The sections of the template fit into this structure:

![The sections of this template next to the parts of IMRaD](docs/imrad/sections.en.svg)

[More about IMRaD](docs/imrad.en.md), also [in Turkish](docs/imrad.tr.md), with the subsections for genetic algorithms, machine learning, deep learning, and heuristics and exact methods.

## Plagiarism

[Plagiarism](docs/plagiarism.en.md) explains what it is, how to avoid it, and why stock sentences are not plagiarism, also [in Turkish](docs/plagiarism.tr.md).

## Tools

[Tools](docs/tools.en.md) explains JabRef for references, Tables Generator for tables and Mermaid for diagrams, also [in Turkish](docs/tools.tr.md).

## AI tools

[AGENTS.md](AGENTS.md) contains rules for AI tools that work in this repository, e.g. not to invent references or results.
[Using AI tools](docs/ai-usage.en.md) explains which tools read it, how to declare AI use and what to check, also [in Turkish](docs/ai-usage.tr.md).

## Folders

| Folder         | What goes in it                                                                     |
|----------------|-------------------------------------------------------------------------------------|
| `article/`     | The article: text, tables, figures, references and journal formats ([guide](article/README.md)) |
| `article/data/` | Small result files that the article cites                                          |
| `code/`        | Experiments, with a small working example ([guide](code/README.md))                 |
| `data/`        | Raw and generated data, not tracked by git ([guide](data/README.md))                |
| `docs/`        | Pages about scientific articles, journals, IMRaD, plagiarism, AI use and tools, for the website ([list of links](docs/README.md)); not needed for your article |
| `submissions/` | Cover letter and response to reviewers ([guide](submissions/README.md))             |

The results flow in one direction:

```text
code/generate_synthetic_data.py → data/ → code/run_experiment.py → article/data/ and article/tables/ → article
```

`article/scripts/audit/audit.py` then checks that the numbers in the text equal the values in `article/data/`.

## Quick start

1. Click *Use this template* on GitHub and clone your new repository.
2. Install [Quarto](https://quarto.org/docs/get-started/), Python 3.10 or newer, and LaTeX for PDF output (`quarto install tinytex`).
3. Run the example and render the article:

   ```bash
   python3 code/generate_synthetic_data.py
   python3 code/run_experiment.py
   cd article
   quarto render --profile elsevier
   python3 scripts/audit/audit.py
   ```

The output is in `article/_output/elsevier/`.
You can also render on GitHub without installing anything: *Actions → Render article → Run workflow*.

## Make it yours

- [ ] Title and keywords in `article/_quarto.yml`, and `article/authors.yml` and `article/abstract.yml`.
- [ ] `CITATION.cff`: it describes this template until you change it.
- [ ] `LICENSE`: see [License](#license).
- [ ] This `README.md`.
- [ ] Replace the example:
  - the scripts in `code/`
  - `article/data/slope-errors.csv` and `article/tables/_table-slope-errors.qmd`
  - the example text in `article/sections/methods/_data-synthetic.qmd` and `article/sections/experimental-results.qmd`
  - the claims in `article/scripts/audit/claims.py` and their functions in `sources.py`

## License

The template is licensed under the [Apache License 2.0](LICENSE).
The journal classes and citation styles in `article/_extensions/` and `article/csl/` keep their own licenses.
The figure with the circles in `docs/scientific-article/` is adapted from Matt Might and licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Choose a license for your own text, data and code; your journal may have rules about the text.

## Issues

Use GitHub issues for bugs, change requests and enhancements.
