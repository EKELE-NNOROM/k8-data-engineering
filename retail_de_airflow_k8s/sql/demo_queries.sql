-- Count landed raw records
SELECT COUNT(*) AS raw_record_count
FROM orders_raw;

-- Count curated records
SELECT COUNT(*) AS curated_record_count
FROM orders_curated;

-- Inspect most recent curated orders
SELECT *
FROM orders_curated
ORDER BY updated_at DESC
LIMIT 20;

-- Inspect daily sales mart
SELECT *
FROM daily_sales_mart
ORDER BY order_date DESC, country_code;

-- Revenue by country
SELECT
    country_code,
    SUM(order_amount) AS revenue
FROM orders_curated
WHERE status != 'cancelled'
GROUP BY country_code
ORDER BY revenue DESC;
