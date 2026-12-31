# Submissions

Blank templates for the letters to the journal:

- `cover-letter.md`
- `response-to-reviewers.md`

Make a folder for each round and copy the templates into it, e.g. `submissions/2027-01-journal-name/`.
Keep the decision letter and the reviews there too, as Markdown.
The files to submit are in `article/_output/<profile>/submission/`.

Git tracks the Markdown files in this folder.
PDF and Word files are generated from them and ignored.
Reviews are confidential, so add them only in a private repository.

To convert a letter to Word:

```bash
quarto pandoc cover-letter.md -o cover-letter.docx
```
