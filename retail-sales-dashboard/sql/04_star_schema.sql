-- 04_star_schema.sql
-- Model the clean data as a star schema (1 fact + 3 dimensions) for Power BI.

-- ---------- dim_customer ----------
DROP TABLE IF EXISTS dim_customer;
CREATE TABLE dim_customer AS
SELECT DISTINCT customer_id, customer_name, segment, region, state, city
FROM clean_sales;

-- ---------- dim_product ----------
DROP TABLE IF EXISTS dim_product;
CREATE TABLE dim_product AS
SELECT DISTINCT product_id, product_name, category, sub_category, unit_price AS list_price
FROM clean_sales;

-- ---------- dim_date (one row per calendar day) ----------
DROP TABLE IF EXISTS dim_date;
CREATE TABLE dim_date AS
WITH RECURSIVE dates(d) AS (
    SELECT MIN(order_date) FROM clean_sales
    UNION ALL
    SELECT date(d, '+1 day') FROM dates
    WHERE d < (SELECT MAX(order_date) FROM clean_sales)
)
SELECT
    d                                              AS date,
    CAST(strftime('%Y', d) AS INTEGER)             AS year,
    'Q' || ((CAST(strftime('%m', d) AS INTEGER) + 2) / 3) AS quarter,
    CAST(strftime('%m', d) AS INTEGER)             AS month_no,
    CASE strftime('%m', d)
        WHEN '01' THEN 'Jan' WHEN '02' THEN 'Feb' WHEN '03' THEN 'Mar' WHEN '04' THEN 'Apr'
        WHEN '05' THEN 'May' WHEN '06' THEN 'Jun' WHEN '07' THEN 'Jul' WHEN '08' THEN 'Aug'
        WHEN '09' THEN 'Sep' WHEN '10' THEN 'Oct' WHEN '11' THEN 'Nov' ELSE 'Dec' END AS month_name,
    strftime('%Y-%m', d)                           AS year_month,
    CASE strftime('%w', d)
        WHEN '0' THEN 'Sun' WHEN '1' THEN 'Mon' WHEN '2' THEN 'Tue' WHEN '3' THEN 'Wed'
        WHEN '4' THEN 'Thu' WHEN '5' THEN 'Fri' ELSE 'Sat' END AS weekday,
    CASE WHEN strftime('%w', d) IN ('0', '6') THEN 'Weekend' ELSE 'Weekday' END AS day_type
FROM dates;

-- ---------- fact_sales ----------
DROP TABLE IF EXISTS fact_sales;
CREATE TABLE fact_sales AS
SELECT sales_line_id, order_id, order_date, ship_date, customer_id, product_id,
       sales_channel, payment_method, quantity, unit_price, discount,
       gross_sales, discount_amount, net_sales, total_cost, profit, days_to_ship
FROM clean_sales;

-- ---------- flat view for Tableau (one wide table is simplest in Tableau Public) ----------
DROP VIEW IF EXISTS vw_sales_flat;
CREATE VIEW vw_sales_flat AS
SELECT f.*, c.customer_name, c.segment, c.region, c.state, c.city,
       p.product_name, p.category, p.sub_category,
       d.year, d.quarter, d.month_no, d.month_name, d.year_month, d.weekday
FROM fact_sales f
JOIN dim_customer c ON c.customer_id = f.customer_id
JOIN dim_product  p ON p.product_id  = f.product_id
JOIN dim_date     d ON d.date        = f.order_date;
