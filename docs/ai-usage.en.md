# Using AI tools

**You may use AI tools for your article, but you must mention it, and you are responsible for every sentence.**
This page explains how to declare AI use, what to check, and how the AI tools learn the rules of this template.

## Declare it from the first week

Most journals want to know which AI tools you used, and for what.
The template has a declaration for this in `article/sections/_back-matter.qmd`:

> During the preparation of this work the authors used [tool] in order to [reason].
> After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article.

Start in the first week: when you use a tool for something new, add it there at once.
At the end you will not remember it.

**Example**: "... the authors used Claude in order to improve the English and debug the code, and ChatGPT in order to find search words."

Before you submit, check the [AI policy of your journal](journal-profiling.en.md): some want other words or another place.
If AI is part of your method, e.g. a language model that labels your data, describe it in the Methods section too.

## What can go wrong

| Risk                         | What to do                                                            |
|------------------------------|-----------------------------------------------------------------------|
| Invented references          | Find every article yourself by its DOI, e.g. with [JabRef](tools.en.md) |
| Wrong numbers                | Take every number from your own results                               |
| Text that you cannot explain | Rewrite it in your own words, or delete it                            |
| Text copied from others      | Read the guide about [plagiarism](plagiarism.en.md)                   |
| Claims that are too strong   | Say only what your results show                                       |
| Confidential or personal data | Do not upload it                                                     |

### May I upload the PDF of an article?

- **Open access article**: yes, if its license allows it, e.g. CC BY.
- **Other articles**: no, because the license of the publisher can forbid it.
  Give the tool only the abstract.

## The rules for AI tools in this template

All rules are in one file in the main folder: [AGENTS.md](https://github.com/ati-ozgur/article-template/blob/main/AGENTS.md).
For example: do not invent references, take results only from `article/data/`, and ask the authors instead of guessing.

If you open the repository with one of these tools, it reads the rules by itself:

| Tool        | File that it reads | What is in the file            |
|-------------|--------------------|--------------------------------|
| Codex       | `AGENTS.md`        | The rules                      |
| Claude Code | `CLAUDE.md`        | One line that loads `AGENTS.md` |
| Gemini CLI  | `GEMINI.md`        | One line that loads `AGENTS.md` |

- **To change a rule**, edit only `AGENTS.md`.
- **In a chat on a web page**, e.g. ChatGPT, Claude or Gemini, the tool does not see these files.
  Copy the text of `AGENTS.md` into your first message.
- AI tools do not always follow the rules, so check everything yourself.

### Why not symbolic links?

`CLAUDE.md` and `GEMINI.md` could be symbolic links to `AGENTS.md`.
This works on Linux and Mac, but on Windows Git often turns such a link into a small text file that contains only the name `AGENTS.md`.
The tool then does not read the rules, and you get no warning.
The line `@./AGENTS.md` works on all systems.

More in the documentation of [Claude Code](https://code.claude.com/docs/en/memory) and [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/gemini-md.md).
