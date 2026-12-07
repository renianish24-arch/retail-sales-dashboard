-- 01_create_raw_table.sql
-- Staging table that holds the CSV exactly as received (everything as TEXT,
-- so a bad value never breaks the import). Tested in SQLite 3.
DROP TABLE IF EXISTS raw_sales;

CREATE TABLE raw_sales (
    order_id        TEXT,
    order_date      TEXT,
    ship_date       TEXT,
    customer_id     TEXT,
    customer_name   TEXT,
    segment         TEXT,
    region          TEXT,
    state           TEXT,
    city            TEXT,
    product_id      TEXT,
    product_name    TEXT,
    category        TEXT,
    sub_category    TEXT,
    sales_channel   TEXT,
    payment_method  TEXT,
    quantity        TEXT,
    unit_price      TEXT,
    discount        TEXT,
    unit_cost       TEXT
);

-- Load data/raw/raw_sales.csv into this table:
--   DB Browser for SQLite : File > Import > Table from CSV file (header row ON, table name raw_sales)
--   sqlite3 CLI           : .mode csv
--                           .import --skip 1 data/raw/raw_sales.csv raw_sales
--   or just run           : python scripts/run_pipeline.py   (does every step for you)
