"""Freight pipeline: CSV files -> raw -> clean -> star schema -> route report."""
import os
from pathlib import Path

import duckdb

HERE = Path(__file__).parent

# Each check counts bad rows, so every answer must be 0.
CHECKS = {
    "shipment_id is unique":
        "SELECT count(*) - count(DISTINCT shipment_id) FROM fact_shipment",
    "every shipment has a known customer":
        "SELECT count(*) FROM fact_shipment ANTI JOIN dim_customer USING (customer_id)",
    "every shipment has a known route":
        "SELECT count(*) FROM fact_shipment ANTI JOIN dim_route USING (destination)",
    "nothing is delivered before pickup":
        "SELECT count(*) FROM fact_shipment WHERE delivered_date < pickup_date",
    "no shipment is lost between raw and clean":
        """SELECT (SELECT count(DISTINCT shipment_id) FROM raw_shipments)
                - (SELECT count(*) FROM fact_shipment)
                - (SELECT count(*) FROM rejected_shipments)""",
}


def run(database="freight.duckdb"):
    os.chdir(HERE)  # the SQL files use paths relative to this folder
    db = duckdb.connect(database)
    for step in sorted(Path("sql").glob("*.sql")):
        db.execute(step.read_text())
        print("ran", step.name)
    for name, query in CHECKS.items():
        bad = db.execute(query).fetchall()[0][0]
        if bad != 0:
            raise ValueError(f"Check failed: {name} ({bad} rows)")
        print("ok ", name)
    return db


if __name__ == "__main__":
    db = run()
    for table in ("raw_shipments", "rejected_shipments", "fact_shipment"):
        print(table, db.execute(f"SELECT count(*) FROM {table}").fetchall()[0][0])
    db.sql("SELECT reject_reason, count(*) AS n FROM rejected_shipments GROUP BY 1").show()
    db.sql("SELECT * FROM route_performance").show()
    db.execute("COPY route_performance TO 'route_performance.csv' (HEADER)")
