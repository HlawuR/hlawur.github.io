-- Load every file exactly as it arrived. Everything stays text for now.
CREATE OR REPLACE TABLE raw_shipments AS
SELECT * FROM read_csv('data/shipments.csv', header = true, all_varchar = true);

CREATE OR REPLACE TABLE raw_customers AS
SELECT * FROM read_csv('data/customers.csv', header = true, all_varchar = true);

CREATE OR REPLACE TABLE raw_cities AS
SELECT * FROM read_csv('data/cities.csv', header = true, all_varchar = true);
