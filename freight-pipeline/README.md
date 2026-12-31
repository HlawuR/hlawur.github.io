# Wholesale freight pipeline

**Question:** which delivery routes from Johannesburg make money, and which run late?

The shipment data is **made up** by `make_data.py`. It is messy on purpose, so there is something to clean.
This is a practice project. It holds no code or data from any employer.

## How it works

```
CSV files  ->  raw tables  ->  checked rows  ->  star schema  ->  route report
                                     |
                                     +->  rejected rows, each with a reason
```

1. `sql/1_raw.sql` loads the files exactly as they arrived.
2. `sql/2_clean.sql` fixes dates, weights and city spellings (DBN becomes Durban), drops repeated rows and gives every bad row a reason.
3. `sql/3_model.sql` builds `fact_shipment`, `dim_customer`, `dim_route` and the final `route_performance` table.
4. `pipeline.py` runs the three files in order, then runs five checks. If a check fails, the run stops and names it.

## Run it

```
pip install -r requirements.txt
python pipeline.py
pytest
```

`python make_data.py` creates the sample files again. The result is saved to `route_performance.csv`.

## Result

2,040 rows come in, 40 repeats are removed, 40 bad rows are set aside and 1,960 shipments reach the report.
In this sample, Polokwane has the best margin (23.6%). Gqeberha has the worst (3.3%), and 21% of its loads arrive late.

## Choices

- **DuckDB** runs from one file with no server, so anyone can try the project. With many users or much more data I would move to PostgreSQL or a cloud warehouse.
- **Full rebuild each run** is simple and safe at this size. With millions of rows I would load only new shipments.
- **Bad rows are kept, not deleted**, so someone can fix them at the source.
