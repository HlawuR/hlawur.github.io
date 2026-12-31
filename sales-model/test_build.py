import duckdb
import pytest

import build


@pytest.fixture(scope="module")
def db():
    return build.build()


def test_star_matches_the_normalised_tables(db):
    build.check(db)


def test_each_dimension_key_is_unique(db):
    for table, key in (("customer", "customer_key"), ("product", "product_key"), ("rep", "rep_key"), ("date", "date_key")):
        total, unique = build.rows(db, f"SELECT count(*), count(DISTINCT {key}) FROM star.dim_{table}")[0]
        assert total == unique


def test_an_order_for_an_unknown_customer_is_refused(db):
    with pytest.raises(duckdb.ConstraintException):
        db.execute("INSERT INTO normalised.customer_order VALUES (999999, DATE '2026-01-01', 999, 1)")


def test_a_zero_quantity_is_refused(db):
    with pytest.raises(duckdb.ConstraintException):
        db.execute("INSERT INTO normalised.order_line VALUES (1, 99, 1, 0, 10, 8)")


def test_the_check_notices_missing_sales():
    db = build.build()
    db.execute("DELETE FROM star.fact_sales WHERE order_id = 1")
    with pytest.raises(ValueError):
        build.check(db)
