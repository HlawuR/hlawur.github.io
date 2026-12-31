"""Load the normalised database, build the star schema, check it, and export it."""
from pathlib import Path

import duckdb
from openpyxl import Workbook
from openpyxl.worksheet.table import Table

HERE = Path(__file__).parent
# Parents come before children, so every foreign key has something to point to.
NORMALISED = ["province", "city", "customer", "sales_rep", "category", "supplier",
              "product", "customer_order", "order_line"]
STAR = ["fact_sales", "dim_date", "dim_customer", "dim_product", "dim_rep"]


def sql(name):
    return (HERE / "sql" / name).read_text()


def rows(db, query):
    return db.execute(query).fetchall()


def build(database=":memory:"):
    db = duckdb.connect(database)
    db.execute("DROP SCHEMA IF EXISTS star CASCADE; DROP SCHEMA IF EXISTS normalised CASCADE;")
    db.execute(sql("1_normalised.sql"))
    for table in NORMALISED:
        db.execute(f"INSERT INTO normalised.{table} SELECT * FROM read_csv('{HERE / 'data' / table}.csv', header = true)")
    db.execute(sql("2_star.sql"))
    return db


def check(db):
    """The star schema must tell exactly the same story as the normalised tables."""
    if rows(db, sql("question_normalised.sql")) != rows(db, sql("question_star.sql")):
        raise ValueError("Sales by province and category do not match")
    lines, facts = (rows(db, f"SELECT count(*) FROM {t}")[0][0] for t in ("normalised.order_line", "star.fact_sales"))
    if lines != facts:
        raise ValueError(f"Expected {lines} rows in fact_sales, found {facts}")
    for dim, key in (("customer", "customer_key"), ("product", "product_key"), ("rep", "rep_key"), ("date", "date_key")):
        if rows(db, f"SELECT count(*) FROM star.fact_sales ANTI JOIN star.dim_{dim} USING ({key})")[0][0]:
            raise ValueError(f"Some sales have no match in dim_{dim}")


def export(db):
    """Save each table as CSV, and all of them in one Excel workbook for reporting tools."""
    book = Workbook()
    book.remove(book.active)
    for name in STAR:
        db.execute(f"COPY star.{name} TO '{HERE / 'star' / name}.csv' (HEADER)")
        result = db.execute(f"SELECT * FROM star.{name}")
        header = [c[0] for c in result.description]
        sheet = book.create_sheet(f"{name}_sheet")
        sheet.append(header)
        for row in result.fetchall():
            sheet.append(row)
        sheet.add_table(Table(displayName=name, ref=sheet.dimensions))
    book.save(HERE / "star" / "sales_star.xlsx")


if __name__ == "__main__":
    db = build(str(HERE / "sales.duckdb"))
    check(db)
    export(db)
    for name in STAR:
        print(name, rows(db, f"SELECT count(*) FROM star.{name}")[0][0])
    print("The star schema matches the normalised database.")
