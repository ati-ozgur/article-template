# Claim table

Written by `python3 scripts/audit/audit.py`, do not edit.
When a value changes, every place listed for its claim must change.

8 claims, 4 with problems.

| Id | Claim | Data file | Places in the text | Status |
|---|---|---|---|---|
| K01 | Success of method A | results.json | Özet (abstract.yml:2); 1 (index.qmd:4); 2 (sections/results.qmd:5); 3 (sections/appendix.qmd:3); Abstract (index.qmd:8) | **MISMATCH: sections/results.qmd:5 (section 2) text '98,0', data 99.04** |
| K02 | Number of runs | results.json | 2 (sections/results.qmd:3); Abstract (index.qmd:8) | ok |
| K03 | Difference and cost | results.json | 2 (sections/results.qmd:6) | ok |
| K04 | Table of medians | errors.csv | 2 (sections/results.qmd:14, sections/results.qmd:15, sections/results.qmd:16) | ok |
| K05 | Runs without a solution | log.txt | — | **NOT FOUND: 0 matches in the text, at least 2 expected** |
| P01 | The error grows with noise | errors.csv | 2 (sections/results.qmd:7) | ok (medians [1.2204, 2.7149, 5.4961]) |
| P02 | A is better than B at every level | errors.csv | 2 (sections/results.qmd:8) | **FALSE: A [1.2204, 2.7149, 5.4961], B [1.31, 2.6, 6.02]** |
| K06 | Missing value in the data | results.json | 2 (sections/results.qmd:10) | **DATA ERROR: data/results.json: no value at 'success.C' (stopped at 'C')** |
