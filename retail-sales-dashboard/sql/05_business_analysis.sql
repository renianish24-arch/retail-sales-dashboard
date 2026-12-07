-- 05_business_analysis.sql
-- Business questions answered with SQL (aggregations, CTEs, window functions).

-- Q1. Headline KPIs
SELECT ROUND(SUM(net_sales), 0)                         AS total_sales,
       ROUND(SUM(profit), 0)                            AS total_profit,
       ROUND(100.0 * SUM(profit) / SUM(net_sales), 1)   AS profit_margin_pct,
       COUNT(DISTINCT order_id)                         AS total_orders,
       ROUND(SUM(net_sales) / COUNT(DISTINCT order_id), 2) AS avg_order_value,
       SUM(quantity)                                    AS units_sold
FROM fact_sales;

-- Q2. Yearly sales and year-over-year growth (window function LAG)
WITH yearly AS (
    SELECT d.year, SUM(f.net_sales) AS sales, SUM(f.profit) AS profit
    FROM fact_sales f JOIN dim_date d ON d.date = f.order_date
    GROUP BY d.year
)
SELECT year,
       ROUND(sales, 0)  AS sales,
       ROUND(profit, 0) AS profit,
       ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY year)) / LAG(sales) OVER (ORDER BY year), 1) AS yoy_growth_pct
FROM yearly ORDER BY year;

-- Q3. Monthly trend with 3-month moving average
WITH monthly AS (
    SELECT d.year_month, SUM(f.net_sales) AS sales
    FROM fact_sales f JOIN dim_date d ON d.date = f.order_date
    GROUP BY d.year_month
)
SELECT year_month, ROUND(sales, 0) AS sales,
       ROUND(AVG(sales) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0) AS moving_avg_3m
FROM monthly ORDER BY year_month;

-- Q4. Sales, profit and margin by category
SELECT p.category,
       ROUND(SUM(f.net_sales), 0) AS sales,
       ROUND(SUM(f.profit), 0)    AS profit,
       ROUND(100.0 * SUM(f.profit) / SUM(f.net_sales), 1) AS margin_pct
FROM fact_sales f JOIN dim_product p ON p.product_id = f.product_id
GROUP BY p.category ORDER BY sales DESC;

-- Q5. Top 10 products by sales, with rank
SELECT * FROM (
    SELECT p.product_name, p.category,
           ROUND(SUM(f.net_sales), 0) AS sales,
           RANK() OVER (ORDER BY SUM(f.net_sales) DESC) AS sales_rank
    FROM fact_sales f JOIN dim_product p ON p.product_id = f.product_id
    GROUP BY p.product_name, p.category
) WHERE sales_rank <= 10;

-- Q6. Region performance and share of total
SELECT c.region,
       ROUND(SUM(f.net_sales), 0) AS sales,
       ROUND(100.0 * SUM(f.net_sales) / SUM(SUM(f.net_sales)) OVER (), 1) AS share_pct,
       ROUND(100.0 * SUM(f.profit) / SUM(f.net_sales), 1) AS margin_pct
FROM fact_sales f JOIN dim_customer c ON c.customer_id = f.customer_id
GROUP BY c.region ORDER BY sales DESC;

-- Q7. Does discounting hurt profit?
SELECT CASE WHEN discount = 0 THEN '0%'
            WHEN discount <= 0.10 THEN '1-10%'
            WHEN discount <= 0.20 THEN '11-20%'
            ELSE '21%+' END AS discount_band,
       COUNT(*) AS lines,
       ROUND(SUM(net_sales), 0) AS sales,
       ROUND(100.0 * SUM(profit) / SUM(net_sales), 1) AS margin_pct
FROM fact_sales GROUP BY discount_band ORDER BY discount_band;

-- Q8. Online vs in-store
SELECT sales_channel, COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(net_sales), 0) AS sales,
       ROUND(AVG(days_to_ship), 1) AS avg_days_to_ship
FROM fact_sales GROUP BY sales_channel;

-- Q9. Top 10 customers by lifetime value within each segment (PARTITION BY)
SELECT * FROM (
    SELECT c.segment, c.customer_name, c.customer_id,
           ROUND(SUM(f.net_sales), 0) AS lifetime_sales,
           COUNT(DISTINCT f.order_id) AS orders,
           ROW_NUMBER() OVER (PARTITION BY c.segment ORDER BY SUM(f.net_sales) DESC) AS rank_in_segment
    FROM fact_sales f JOIN dim_customer c ON c.customer_id = f.customer_id
    GROUP BY c.segment, c.customer_name, c.customer_id
) WHERE rank_in_segment <= 3
ORDER BY segment, rank_in_segment;
