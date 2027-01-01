# Rules for AI tools

This repository contains a scientific article, written in Markdown with Quarto.
The authors are usually students, and they are responsible for every sentence: help them to write, and do not invent anything for them.

## Do not invent

- **References**: cite only entries that are in `article/references/*.bib`.
  If a reference is missing, say so and suggest search words.
  Never write a BibTeX entry or a DOI from memory.
- **Numbers**: take results only from `article/data/` or from the output of the code.
  Never estimate, round up or fill in a missing result.
- **Facts about the work**: if you do not know what the authors did, ask them.
  Write `[TODO: question]` in the text instead of guessing.
- **Journal rules**: the AI policy, limits and fees must come from the page of the journal, not from memory.

## When you write text

- Work only on the section that you were asked about.
- Follow the writing advice in the `::: {.advice-en}` and `::: {.advice-tr}` blocks of that section.
  Delete a block only when the authors ask for it.
- Use simple, clear sentences that the authors can explain themselves.
  After a longer text, say which statements they must check.
- Do not claim more than the results show.
  Write "significant" only for the result of a statistical test.
- Do not copy sentences from other articles, also not with small changes.
  General phrases are fine, see `docs/plagiarism.en.md`.
- Start a new line after each sentence, so that git shows changes clearly.

## When you write code

- Code belongs in `code/`, large data in `data/`, and small results that the article cites in `article/data/`.
- Let the code write the result tables in `article/tables/`; do not type results by hand.
- Fix the random seeds, and explain the code so that the authors can explain it to others.
- Do not change results, or leave out bad ones, to make the article look better.

## Declaration of AI use

When you have helped with something new, remind the authors to add the tool and the purpose to the `.ai-declaration` block in `article/sections/_back-matter.qmd`.

## Useful commands

```bash
cd article
quarto render --profile default    # render the article
python3 scripts/audit/audit.py     # compare numbers in the text with article/data/
```

The structure of the article is explained in `article/README.md`, and the sections in `docs/imrad.en.md`.
