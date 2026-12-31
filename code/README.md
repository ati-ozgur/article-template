# Code

The experiments behind the article.
The example fits a line to synthetic data and measures how the error grows with the noise.

```bash
python3 code/generate_synthetic_data.py   # writes data/synthetic.csv
python3 code/run_experiment.py            # writes article/data/ and article/tables/
```

- Write large files to `data/`, which git ignores.
- Write the results that the article cites to `article/data/` and commit them.
- Generate tables with code, as `run_experiment.py` does, instead of copying numbers by hand.
- Fix the random seed, so that others get the same numbers.

After the results change, run `python3 article/scripts/audit/audit.py`.
It lists the numbers in the text that are now out of date.

The example needs only Python 3.10 or newer.
Dependencies go in `pyproject.toml`: with [uv](https://docs.astral.sh/uv/), add one with `uv add --project code numpy` and run a script with `uv run --project code code/run_experiment.py`.
Commit the `uv.lock` file that uv writes.
