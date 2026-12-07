-- 02_data_quality_checks.sql
-- Profile the raw data BEFORE cleaning. Each query surfaces one problem
-- that 03_clean_sales.sql fixes.

-- 1. Row count vs. distinct rows (exact duplicates)
SELECT COUNT(*) AS total_rows,
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_sales)) AS distinct_rows
FROM raw_sales;

-- 2. Inconsistent region labels (spaces / lower case)
SELECT region, COUNT(*) AS rows_
FROM raw_sales GROUP BY region ORDER BY rows_ DESC;

-- 3. Inconsistent category labels (upper case)
SELECT category, COUNT(*) AS rows_
FROM raw_sales GROUP BY category ORDER BY category;

-- 4. Dates not in ISO format (YYYY-MM-DD)
SELECT COUNT(*) AS non_iso_order_dates
FROM raw_sales WHERE order_date NOT LIKE '____-__-__';

-- 5. Missing values
SELECT SUM(CASE WHEN ship_date = '' OR ship_date IS NULL THEN 1 ELSE 0 END) AS missing_ship_date,
       SUM(CASE WHEN discount  = '' OR discount  IS NULL THEN 1 ELSE 0 END) AS missing_discount
FROM raw_sales;

-- 6. Invalid quantities
SELECT COUNT(*) AS invalid_quantity
FROM raw_sales WHERE CAST(quantity AS INTEGER) <= 0;
