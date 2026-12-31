-- Fix types and spellings, drop repeated rows, and give each bad row a reason.
CREATE OR REPLACE TABLE checked_shipments AS
WITH typed AS (
    SELECT DISTINCT
        s.shipment_id,
        s.customer_id,
        c.city AS destination,
        CAST(coalesce(try_strptime(s.pickup_date,    '%Y-%m-%d'),
                      try_strptime(s.pickup_date,    '%d/%m/%Y')) AS DATE) AS pickup_date,
        CAST(coalesce(try_strptime(s.promised_date,  '%Y-%m-%d'),
                      try_strptime(s.promised_date,  '%d/%m/%Y')) AS DATE) AS promised_date,
        CAST(coalesce(try_strptime(s.delivered_date, '%Y-%m-%d'),
                      try_strptime(s.delivered_date, '%d/%m/%Y')) AS DATE) AS delivered_date,
        TRY_CAST(replace(s.weight, ' kg', '') AS INTEGER) AS weight_kg,
        TRY_CAST(s.price_zar AS DECIMAL(12, 2)) AS price_zar,
        TRY_CAST(s.cost_zar  AS DECIMAL(12, 2)) AS cost_zar
    FROM raw_shipments s
    LEFT JOIN raw_cities c ON lower(trim(s.destination)) = c.spelling
)
SELECT
    *,
    CASE
        WHEN destination IS NULL THEN 'unknown city'
        WHEN customer_id IS NULL
          OR customer_id NOT IN (SELECT customer_id FROM raw_customers) THEN 'unknown customer'
        WHEN weight_kg IS NULL OR weight_kg <= 0 THEN 'bad weight'
        WHEN pickup_date IS NULL OR promised_date IS NULL OR delivered_date IS NULL THEN 'bad date'
        WHEN price_zar IS NULL OR cost_zar IS NULL THEN 'bad amount'
    END AS reject_reason
FROM typed;

CREATE OR REPLACE TABLE rejected_shipments AS
SELECT * FROM checked_shipments WHERE reject_reason IS NOT NULL;
