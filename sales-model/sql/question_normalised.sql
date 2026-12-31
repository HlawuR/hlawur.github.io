-- From the normalised tables: 6 joins
SELECT p.province_name AS province,
       ca.category_name AS category,
       sum(l.quantity * l.unit_price) AS sales
FROM normalised.order_line l
JOIN normalised.customer_order o USING (order_id)
JOIN normalised.customer c USING (customer_id)
JOIN normalised.city ci USING (city_id)
JOIN normalised.province p USING (province_id)
JOIN normalised.product pr USING (product_id)
JOIN normalised.category ca USING (category_id)
GROUP BY 1, 2
ORDER BY 1, 2;
