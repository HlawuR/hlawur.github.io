-- The denormalised model for reporting: one fact table and four dimensions.
CREATE SCHEMA star;

-- City and province are folded into the customer.
CREATE TABLE star.dim_customer AS
SELECT c.customer_id AS customer_key, c.customer_name, c.segment, ci.city_name AS city, p.province_name AS province
FROM normalised.customer c
JOIN normalised.city ci USING (city_id)
JOIN normalised.province p USING (province_id)
ORDER BY 1;

-- Category and supplier are folded into the product.
CREATE TABLE star.dim_product AS
SELECT pr.product_id AS product_key, pr.product_name, ca.category_name AS category, s.supplier_name AS supplier
FROM normalised.product pr
JOIN normalised.category ca USING (category_id)
JOIN normalised.supplier s USING (supplier_id)
ORDER BY 1;

CREATE TABLE star.dim_rep AS
SELECT rep_id AS rep_key, rep_name FROM normalised.sales_rep ORDER BY 1;

-- One row for every day, so months without sales still show on a chart.
CREATE TABLE star.dim_date AS
SELECT
    CAST(d AS DATE) AS date_key,
    CAST(year(d) AS INTEGER) AS year,
    'Q' || quarter(d) AS quarter,
    CAST(month(d) AS INTEGER) AS month_number,
    strftime(d, '%b') AS month_name
FROM generate_series(DATE '2025-01-01', DATE '2026-12-31', INTERVAL 1 DAY) AS t(d)
ORDER BY 1;

-- Grain: one row for each product on each order.
CREATE TABLE star.fact_sales AS
SELECT
    l.order_id, l.line_no,
    o.order_date AS date_key, o.customer_id AS customer_key, l.product_id AS product_key, o.rep_id AS rep_key,
    l.quantity,
    CAST(l.quantity * l.unit_price AS DECIMAL(12, 2)) AS sales,
    CAST(l.quantity * l.unit_cost  AS DECIMAL(12, 2)) AS cost,
    CAST(l.quantity * (l.unit_price - l.unit_cost) AS DECIMAL(12, 2)) AS profit
FROM normalised.order_line l
JOIN normalised.customer_order o USING (order_id)
ORDER BY 1, 2;
