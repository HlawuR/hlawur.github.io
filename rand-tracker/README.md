# Rand tracker

**Question:** how is the rand moving against the US dollar each month?

This project uses **real data**: daily rates published by the US Federal Reserve, taken from the public
[datasets/exchange-rates](https://github.com/datasets/exchange-rates) repository.

## How it works

1. **Download** the file and keep an untouched copy in `raw/`, named by date.
2. **Load only what is new.** The first run loads the full history. Later runs start 30 days before the last loaded date, so late corrections are picked up too.
3. **Build** `rand_monthly`, with the average, lowest and highest rate for each month.

The date is the primary key, so running it twice never creates duplicates.
A zero or negative rate stops the load.

## Run it

```
pip install -r requirements.txt
python pipeline.py
pytest
```

The result is saved to `output/rand_monthly.csv`.

## Schedule

`.github/workflows/rand-tracker.yml`, in the main folder of this repository, runs the pipeline every weekday morning on GitHub Actions.
It keeps the database in the Actions cache. If the cache is ever cleared, the next run reloads the full history.

## Choices

- **A 30-day overlap** costs a few extra rows and catches corrections. A correction older than that would be missed until a full reload.
- **GitHub Actions** is enough for one daily job. With many jobs that depend on each other I would use Airflow.
