-- From the star schema: 2 joins
SELECT c.province, p.category,
       sum(f.sales) AS sales
FROM star.fact_sales f
JOIN star.dim_customer c USING (customer_key)
JOIN star.dim_product p USING (product_key)
GROUP BY 1, 2
ORDER BY 1, 2;
