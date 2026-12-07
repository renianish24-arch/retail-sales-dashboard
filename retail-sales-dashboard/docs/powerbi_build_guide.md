# Power BI dashboard: step-by-step build guide

Tool: **Power BI Desktop** (free, Windows). Time: about 2 to 3 hours the first time.

## 1. Load the data
1. Open Power BI Desktop > **Get data > Text/CSV**.
2. Load these four files from `data/prepared/`: `fact_sales.csv`, `dim_customer.csv`, `dim_product.csv`, `dim_date.csv`.
3. In **Transform data** (Power Query) check the column types:
   - `fact_sales[order_date]`, `fact_sales[ship_date]`, `dim_date[date]` → **Date**
   - money columns (`net_sales`, `profit`, `gross_sales`, `total_cost`, `discount_amount`, `unit_price`) → **Fixed decimal number**
   - `discount` → **Percentage**
4. **Close & Apply**.

## 2. Build the data model (star schema)
In **Model view** create these relationships (all *many-to-one, single direction*):

| From (many)              | To (one)                 |
|--------------------------|--------------------------|
| `fact_sales[order_date]` | `dim_date[date]`         |
| `fact_sales[customer_id]`| `dim_customer[customer_id]` |
| `fact_sales[product_id]` | `dim_product[product_id]`|

Then select `dim_date` > **Table tools > Mark as date table** > column `date`.
Sort `dim_date[month_name]` by `dim_date[month_no]` (Column tools > Sort by column).

## 3. Create a measures table and DAX measures
**Home > Enter data**, name the table `_Measures`, load it, then add these measures:

```DAX
Total Sales      = SUM ( fact_sales[net_sales] )
Total Profit     = SUM ( fact_sales[profit] )
Profit Margin %  = DIVIDE ( [Total Profit], [Total Sales] )
Total Orders     = DISTINCTCOUNT ( fact_sales[order_id] )
Units Sold       = SUM ( fact_sales[quantity] )
Avg Order Value  = DIVIDE ( [Total Sales], [Total Orders] )
Total Customers  = DISTINCTCOUNT ( fact_sales[customer_id] )
Discount Given   = SUM ( fact_sales[discount_amount] )

Sales LY         = CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( dim_date[date] ) )
Sales YoY %      = DIVIDE ( [Total Sales] - [Sales LY], [Sales LY] )
Sales YTD        = TOTALYTD ( [Total Sales], dim_date[date] )
Profit LY        = CALCULATE ( [Total Profit], SAMEPERIODLASTYEAR ( dim_date[date] ) )
Profit YoY %     = DIVIDE ( [Total Profit] - [Profit LY], [Profit LY] )

Avg Days to Ship = AVERAGE ( fact_sales[days_to_ship] )

-- Arrow + colour for KPI cards
YoY Arrow = IF ( [Sales YoY %] >= 0, "▲ ", "▼ " ) & FORMAT ( [Sales YoY %], "0.0%" )
YoY Color = IF ( [Sales YoY %] >= 0, "#1A7F37", "#C62828" )
```

Format: currency measures as `$#,0` (or `$#,0.0,,"M"` for millions on cards), percentages as `0.0%`.

## 4. Page 1: "Sales Overview"
Canvas 1280 × 720. Suggested layout:

```
+-----------------------------------------------------------------+
| Retail Sales Dashboard            [Year slicer] [Region slicer] |
+-----------+-----------+-----------+-----------+-----------------+
| Sales     | Profit    | Margin %  | Orders    | Avg Order Value |  <- 5 KPI cards
+-----------+-----------+-----------+-----------+-----------------+
| Monthly Sales vs Last Year (line)  | Sales by Category (bar)     |
|                                    |                             |
+------------------------------------+-----------------------------+
| Sales by Region (map or bar)       | Top 10 Products (bar)       |
+------------------------------------+-----------------------------+
```

| Visual | Fields |
|---|---|
| KPI cards (new Card visual) | `Total Sales`, `Total Profit`, `Profit Margin %`, `Total Orders`, `Avg Order Value`; add `YoY Arrow` as the reference label, coloured with `YoY Color` (conditional formatting > Field value) |
| Line chart | X: `dim_date[year_month]`, Y: `Total Sales` and `Sales LY` |
| Clustered bar | Y: `dim_product[category]`, X: `Total Sales`, tooltip `Profit Margin %` |
| Filled map / bar | `dim_customer[state]` (map) or `region` (bar), `Total Sales` |
| Bar (Top N) | `dim_product[product_name]`, `Total Sales`; Filters pane > Top N = 10 by `Total Sales` |
| Slicers | `dim_date[year]` (dropdown), `dim_customer[region]`, `dim_customer[segment]` |

## 5. Page 2: "Profitability & Customers"
- **Matrix**: rows `category` > `sub_category`, values `Total Sales`, `Total Profit`, `Profit Margin %`; conditional formatting (background colour scale) on margin.
- **Column chart**: discount band vs margin. Add a calculated column to `fact_sales`:
  ```DAX
  Discount Band = SWITCH ( TRUE (),
      fact_sales[discount] = 0, "0%",
      fact_sales[discount] <= 0.10, "1-10%",
      fact_sales[discount] <= 0.20, "11-20%",
      "21%+" )
  ```
  then plot `Discount Band` vs `Profit Margin %`. This shows that heavy discounts make lines unprofitable.
- **Donut**: `sales_channel` by `Total Sales` (Online vs In-Store).
- **Bar**: `segment` by `Total Sales`.
- **Table**: top customers (`customer_name`, `segment`, `Total Sales`, `Total Orders`), Top N 10.

## 6. Polish (what makes it look professional)
- One colour theme: **View > Themes** (pick one, or import a JSON theme).
- Titles that state the insight, for example "Electronics drives 65% of sales but has the lowest margin".
- Add a **drill-through** page from Category to Product, and **tooltips** pages if you want an extra skill to mention.
- Turn on **Edit interactions** so slicers filter all visuals correctly.

## 7. Share it
- Save as `retail_sales_dashboard.pbix` in the `powerbi/` folder.
- Export **File > Export > PDF** and take PNG screenshots of each page into `images/` for the README.
- *Publish to web* needs a work/school Power BI account. If you only have a personal email, put the `.pbix`, PDF and screenshots on GitHub and link those from your resume (this is normal for portfolio projects).
