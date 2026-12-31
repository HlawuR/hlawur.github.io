-- A small star schema: one fact table and two dimensions.
CREATE OR REPLACE TABLE dim_customer AS
SELECT customer_id, customer_name, industry FROM raw_customers;

CREATE OR REPLACE TABLE dim_route AS
SELECT DISTINCT
    city AS destination,
    'Johannesburg' AS origin,
    CAST(distance_km AS INTEGER) AS distance_km
FROM raw_cities;

CREATE OR REPLACE TABLE fact_shipment AS
SELECT
    shipment_id, customer_id, destination,
    pickup_date, promised_date, delivered_date,
    weight_kg, price_zar, cost_zar,
    price_zar - cost_zar AS profit_zar,
    delivered_date > promised_date AS is_late
FROM checked_shipments
WHERE reject_reason IS NULL;

-- The table that answers the question: which routes make money, and which run late?
CREATE OR REPLACE TABLE route_performance AS
SELECT
    r.destination,
    r.distance_km,
    count(*) AS shipments,
    round(sum(f.price_zar)) AS revenue_zar,
    round(sum(f.profit_zar)) AS profit_zar,
    round(100 * sum(f.profit_zar) / sum(f.price_zar), 1) AS margin_pct,
    round(100 * avg(CAST(f.is_late AS INTEGER)), 1) AS late_pct
FROM fact_shipment f
JOIN dim_route r USING (destination)
GROUP BY r.destination, r.distance_km
ORDER BY margin_pct DESC;
