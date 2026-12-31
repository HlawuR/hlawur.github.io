"""Rand tracker: download daily rates, load only what is new, build a monthly table."""
import sys
from datetime import date
from pathlib import Path
from urllib.request import urlopen

import duckdb

HERE = Path(__file__).parent
URL = "https://raw.githubusercontent.com/datasets/exchange-rates/main/data/daily.csv"

SETUP = """
CREATE TABLE IF NOT EXISTS rand_daily (
    rate_date DATE PRIMARY KEY,
    zar_per_usd DOUBLE NOT NULL CHECK (zar_per_usd > 0)
)"""

# Start 30 days before the last loaded date, so late corrections are picked up too.
LOAD = """
INSERT OR REPLACE INTO rand_daily
SELECT CAST("Date" AS DATE), CAST("Exchange rate" AS DOUBLE)
FROM read_csv(?, header = true, all_varchar = true)
WHERE "Country" = 'South Africa'
  AND "Exchange rate" IS NOT NULL            -- weekends and holidays are blank
  AND CAST("Date" AS DATE) >= ?"""

MONTHLY = """
CREATE OR REPLACE TABLE rand_monthly AS
SELECT
    CAST(date_trunc('month', rate_date) AS DATE) AS month,
    round(avg(zar_per_usd), 4) AS average_rate,
    min(zar_per_usd) AS lowest_rate,
    max(zar_per_usd) AS highest_rate,
    count(*) AS days
FROM rand_daily
GROUP BY 1
ORDER BY 1"""


def download():
    """Save today's file untouched, so a load can be repeated later."""
    file = HERE / "raw" / f"{date.today()}.csv"
    file.parent.mkdir(exist_ok=True)
    with urlopen(URL, timeout=60) as response:
        file.write_bytes(response.read())
    return file


def load(db, file):
    """Load new rows and return how many rows were read from the file."""
    db.execute(SETUP)
    start = db.execute(
        "SELECT coalesce(max(rate_date) - 30, DATE '1900-01-01') FROM rand_daily").fetchall()[0][0]
    rows = db.execute(LOAD, [str(file), start]).fetchall()[0][0]
    db.execute(MONTHLY)
    return rows


if __name__ == "__main__":
    file = Path(sys.argv[1]) if len(sys.argv) > 1 else download()
    db = duckdb.connect(str(HERE / "rand.duckdb"))
    print("rows loaded this run:", load(db, file))
    print("rows in rand_daily:  ", db.execute("SELECT count(*) FROM rand_daily").fetchall()[0][0])
    db.sql("SELECT * FROM rand_monthly ORDER BY month DESC LIMIT 6").show()
    (HERE / "output").mkdir(exist_ok=True)
    db.execute(f"COPY rand_monthly TO '{HERE / 'output' / 'rand_monthly.csv'}' (HEADER)")
