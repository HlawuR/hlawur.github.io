import duckdb
import pytest

import pipeline

DAY_1 = """Date,Country,Exchange rate
2026-01-05,South Africa,16.50
2026-01-06,South Africa,16.60
2026-01-06,Brazil,5.40
2026-01-07,South Africa,
"""


@pytest.fixture
def db():
    return duckdb.connect(":memory:")


def write(folder, text):
    file = folder / "rates.csv"
    file.write_text(text)
    return file


def test_keeps_only_south_africa_and_skips_blank_days(db, tmp_path):
    assert pipeline.load(db, write(tmp_path, DAY_1)) == 2


def test_running_twice_adds_no_duplicates(db, tmp_path):
    file = write(tmp_path, DAY_1)
    pipeline.load(db, file)
    pipeline.load(db, file)
    assert db.execute("SELECT count(*) FROM rand_daily").fetchall()[0][0] == 2


def test_new_days_are_added_and_corrections_replace_old_values(db, tmp_path):
    pipeline.load(db, write(tmp_path, DAY_1))
    day_2 = DAY_1.replace("16.60", "16.70") + "2026-01-08,South Africa,16.80\n"
    pipeline.load(db, write(tmp_path, day_2))
    rates = [r[0] for r in db.execute(
        "SELECT zar_per_usd FROM rand_daily ORDER BY rate_date").fetchall()]
    assert rates == [16.50, 16.70, 16.80]


def test_old_rows_are_not_loaded_again(db, tmp_path):
    pipeline.load(db, write(tmp_path, DAY_1))
    later = DAY_1 + "2026-03-20,South Africa,16.90\n"
    pipeline.load(db, write(tmp_path, later))
    assert pipeline.load(db, write(tmp_path, later)) == 1


def test_a_broken_rate_stops_the_load(db, tmp_path):
    with pytest.raises(duckdb.Error):
        pipeline.load(db, write(tmp_path, DAY_1.replace("16.60", "-1")))
