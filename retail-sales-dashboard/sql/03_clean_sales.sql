-- 03_clean_sales.sql
-- Build a clean, typed, de-duplicated table with calculated measures.
DROP TABLE IF EXISTS clean_sales;

CREATE TABLE clean_sales AS
WITH dedup AS (                     -- remove exact duplicate rows
    SELECT DISTINCT * FROM raw_sales
),
standardised AS (
    SELECT
        TRIM(order_id)                                   AS order_id,
        -- convert MM/DD/YYYY to ISO YYYY-MM-DD
        CASE WHEN order_date LIKE '__/__/____'
             THEN substr(order_date, 7, 4) || '-' || substr(order_date, 1, 2) || '-' || substr(order_date, 4, 2)
             ELSE order_date END                         AS order_date,
        NULLIF(TRIM(ship_date), '')                      AS ship_date,
        TRIM(customer_id)                                AS customer_id,
        TRIM(customer_name)                              AS customer_name,
        TRIM(segment)                                    AS segment,
        -- ' north ' -> 'North'
        UPPER(substr(TRIM(region), 1, 1)) || LOWER(substr(TRIM(region), 2)) AS region,
        TRIM(state)                                      AS state,
        TRIM(city)                                       AS city,
        TRIM(product_id)                                 AS product_id,
        TRIM(product_name)                               AS product_name,
        -- 'OFFICE SUPPLIES' -> 'Office Supplies'
        CASE UPPER(TRIM(category))
             WHEN 'ELECTRONICS'     THEN 'Electronics'
             WHEN 'FURNITURE'       THEN 'Furniture'
             WHEN 'OFFICE SUPPLIES' THEN 'Office Supplies'
             WHEN 'CLOTHING'        THEN 'Clothing'
             ELSE TRIM(category) END                     AS category,
        TRIM(sub_category)                               AS sub_category,
        TRIM(sales_channel)                              AS sales_channel,
        TRIM(payment_method)                             AS payment_method,
        CAST(quantity AS INTEGER)                        AS quantity,
        CAST(unit_price AS REAL)                         AS unit_price,
        COALESCE(CAST(NULLIF(TRIM(discount), '') AS REAL), 0)  AS discount,   -- missing discount = no discount
        CAST(unit_cost AS REAL)                          AS unit_cost
    FROM dedup
)
SELECT
    ROW_NUMBER() OVER (ORDER BY order_date, order_id, product_id) AS sales_line_id,
    s.*,
    ROUND(quantity * unit_price, 2)                               AS gross_sales,
    ROUND(quantity * unit_price * discount, 2)                    AS discount_amount,
    ROUND(quantity * unit_price * (1 - discount), 2)              AS net_sales,
    ROUND(quantity * unit_cost, 2)                                AS total_cost,
    ROUND(quantity * unit_price * (1 - discount) - quantity * unit_cost, 2) AS profit,
    CAST(julianday(ship_date) - julianday(order_date) AS INTEGER) AS days_to_ship
FROM standardised s
WHERE quantity > 0;                 -- drop invalid lines

-- Sanity check
SELECT COUNT(*) AS clean_rows, ROUND(SUM(net_sales), 2) AS total_net_sales FROM clean_sales;
