import pytest

import pipeline


@pytest.fixture
def db():
    return pipeline.run(":memory:")


def test_repeated_rows_are_removed(db):
    raw, unique = db.execute(
        "SELECT count(*), count(DISTINCT shipment_id) FROM raw_shipments").fetchall()[0]
    assert raw > unique  # the sample file does contain repeats
    kept = db.execute("SELECT count(*) FROM checked_shipments").fetchall()[0][0]
    assert kept == unique


def test_every_rejected_row_has_a_reason(db):
    reasons = {r[0] for r in db.execute(
        "SELECT DISTINCT reject_reason FROM rejected_shipments").fetchall()}
    assert reasons == {"bad weight", "unknown customer"}


def test_running_twice_gives_the_same_answer(tmp_path):
    file = str(tmp_path / "test.duckdb")
    results = []
    for _ in range(2):
        db = pipeline.run(file)
        results.append(db.execute("SELECT * FROM route_performance").fetchall())
        db.close()
    assert results[0] == results[1]


def test_a_failed_check_stops_the_run(monkeypatch):
    monkeypatch.setitem(pipeline.CHECKS, "always fails", "SELECT 3")
    with pytest.raises(ValueError, match="always fails"):
        pipeline.run(":memory:")
