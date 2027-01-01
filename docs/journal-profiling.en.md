# Journal profiling

**Choose your journal before you write, because its readers and rules shape your article.**
Journal profiling has two parts: first check whether the journal fits your topic, then collect its facts.
Do part 1 for 2-3 journals, and part 2 only for the journal that you choose.
The [journal finders](journal-finder.en.md) help you to find the first 2-3 journals.

## The decision

```mermaid
flowchart TD
  A([Choose 2-3 journals]) --> B[Search each journal for similar articles<br>from the last 5 years]
  B --> C{How many suitable<br>articles?}
  C -- 5 or more --> D[The journal fits]
  C -- 3 or 4 --> E{Does your advisor<br>agree?}
  C -- 0 to 2 --> F[Write down the reason<br>and try another journal]
  E -- Yes --> D
  E -- No --> F
  F --> B
  D --> G[Choose the best journal<br>with your advisor]
  G --> H[Part 2: collect its facts]
  H --> I{Can you follow<br>its rules?}
  I -- Yes --> J([Write for this journal])
  I -- No --> K[Take the next journal that fits]
  K --> H
```

## Part 1: does the journal fit?

If a journal has no recent articles with your method or in your field, it is not suitable for your article.
Its editor will probably reject the article without sending it to reviewers (desk reject).

### Preliminary search

Write these down for each journal:

| What                     | Your answer                                          |
|--------------------------|------------------------------------------------------|
| Journal                  | Name and link                                        |
| Topic of your article    | One sentence                                         |
| Search words             | E.g. "genetic algorithm" and "scheduling"            |
| Where you searched       | The journal's own page, DergiPark, Google Scholar    |
| Date of the search       |                                                      |
| Number of results        | From the last 5 years                                |

### 5 recent articles

Find 5 articles of the journal that are similar to yours.
You do not have to read them completely: the title and the abstract are enough here.

| Article (with DOI) | Year | What is the same: method, problem or field? | What is similar, in one sentence |
|--------------------|------|---------------------------------------------|----------------------------------|
| 1.                 |      |                                             |                                  |
| 2.                 |      |                                             |                                  |
| 3.                 |      |                                             |                                  |
| 4.                 |      |                                             |                                  |
| 5.                 |      |                                             |                                  |

- **5 or more suitable articles**: the journal fits.
- **3 or 4**: ask your advisor.
- **Fewer than 3**: try another journal.

Add these articles to `article/references/target-journal.bib`: you will cite 3-5 of them in your Introduction.
Read at least the abstract, method and results of every article before you cite it.

### Rejected journals

Write down why a journal did not fit, so that nobody checks it again.

| Journal | Reason | Date |
|---------|--------|------|
|         |        |      |

## Part 2: facts about the journal

Fill in this table for the journal that you chose.
Write the value, a link to the page where you found it, and the date.

| Group            | Question                                                        | Value, link and date |
|------------------|-----------------------------------------------------------------|----------------------|
| **Index**        | Is it in TR Dizin?                                              |                      |
|                  | Is it in Scopus or Web of Science, and in which quartile?       |                      |
| **Language**     | Turkish, English or both?                                       |                      |
|                  | Does a Turkish article need an English title and abstract?      |                      |
| **AI policy**    | What is allowed?                                                |                      |
|                  | What must you declare, and where?                               |                      |
| **Time**         | How many days to the first decision (accept or reject)?         |                      |
|                  | How many days to acceptance?                                    |                      |
|                  | What is the acceptance rate?                                    |                      |
| **Cost**         | Is there a fee, and when is it paid?                            |                      |
|                  | Is it open access?                                              |                      |
| **Rules**        | Which article type suits you?                                   |                      |
|                  | What are the limits for the article and the abstract?           |                      |
|                  | Which citation style?                                           |                      |
|                  | Is the review blind, so that you must hide your names?          |                      |
|                  | Is an ethics approval or statement needed?                      |                      |
|                  | Must you share data or code?                                    |                      |
| **Template**     | Word or LaTeX? Add the link to the template.                    |                      |
| **Readers**      | Do they know your method, or do you need a Background section?  |                      |

- **The AI policy must come from the journal's own page**, never from memory or from the answer of an AI tool.
  If the journal has no policy, look at the page of its publisher, or ask the editor.
- **Do not guess.**
  If the journal does not publish a value, write "not published".
- **Time**: if the journal does not give it, look at the dates in the 5 articles: many show when they were received and accepted.
- **Template**: most journals give a Word or LaTeX template, not a Quarto template.
  Write your article here in Quarto, render it to Word or LaTeX, and move it into the template of the journal before you submit.

### Where to look

- [TR Dizin](https://search.trdizin.gov.tr): the journals and articles in TR Dizin.
- [DergiPark](https://dergipark.org.tr): the pages of many Turkish journals, with their rules.
- [Scopus Sources](https://www.scopus.com/sources) and [Web of Science Master Journal List](https://mjl.clarivate.com): is the journal in the index?
- [SCImago Journal Rank](https://www.scimagojr.com): quartiles, calculated from Scopus data.

A journal can be in an index one year and removed the next, so check the index itself, not only the logo on the journal's page.

## Next step

Continue with [IMRaD, the structure of the article](imrad.en.md).
