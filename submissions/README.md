# Submissions

Blank templates for the letters to the journal:

- `cover-letter.md`
- `response-to-reviewers.md`

Make a folder for each round and copy the templates into it, e.g. `submissions/2027-01-journal-name/`.
Keep the files you submitted, the decision letter and the reviews there too.
The files to submit are in `article/_output/<profile>/submission/`.

**Reviews are confidential.**
Git therefore ignores all subfolders of this folder, so back them up yourself.
If your repository is private and stays private, delete the line `/submissions/*/` in `.gitignore` to track them.

To convert a letter to Word:

```bash
quarto pandoc cover-letter.md -o cover-letter.docx
```
