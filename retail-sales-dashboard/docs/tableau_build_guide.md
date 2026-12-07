# Tableau Public dashboard: step-by-step build guide

Tool: **Tableau Public** (free desktop app, Windows/Mac) and a free Tableau Public account. Time: about 2 hours.

## 1. Connect to the data
1. Open Tableau Public > **Connect > To a File > Text file**.
2. Choose `data/prepared/sales_flat_for_tableau.csv` (one wide table, already joined by SQL in `vw_sales_flat`).
3. On the data source page check types: `order_date`, `ship_date` → **Date**; `discount` → number; `year` → change to **Dimension / String** so it isn't summed.
4. Rename the data source to `Retail Sales`.

## 2. Calculated fields
Create these (Analysis > Create Calculated Field):

```
Profit Margin        SUM([profit]) / SUM([net_sales])
Total Orders         COUNTD([order_id])
Avg Order Value      SUM([net_sales]) / COUNTD([order_id])

Current Year         { MAX(YEAR([order_date])) }
CY Sales             IF YEAR([order_date]) = [Current Year] THEN [net_sales] END
PY Sales             IF YEAR([order_date]) = [Current Year] - 1 THEN [net_sales] END
Sales YoY %          (SUM([CY Sales]) - SUM([PY Sales])) / SUM([PY Sales])

Discount Band        IF [discount] = 0 THEN "0%"
                     ELSEIF [discount] <= 0.10 THEN "1-10%"
                     ELSEIF [discount] <= 0.20 THEN "11-20%"
                     ELSE "21%+" END

Profit Status        IF SUM([profit]) >= 0 THEN "Profitable" ELSE "Loss" END
```

Optional: a **parameter** `Select Year` (integer, list 2023 / 2024 / 2025) and use it instead of `Current Year` so the user can choose the year.

## 3. Worksheets
| Sheet | How to build |
|---|---|
| **KPI – Sales** | `SUM(net_sales)` on Text; format `$#,##0,K`. Duplicate for Profit, Profit Margin, Total Orders, Avg Order Value. |
| **Sales Trend** | Columns: `MONTH(order_date)` (continuous, green pill); Rows: `SUM(net_sales)`; Color: `YEAR(order_date)` → one line per year. |
| **Category Performance** | Rows: `category`; Columns: `SUM(net_sales)`; Color: `Profit Margin` (red→green diverging); sort descending. |
| **Sales by State (map)** | Double-click `state` (set Geographic Role = State/Province, country = United States); Color: `SUM(net_sales)`; Tooltip: `Profit Margin`. |
| **Top 10 Products** | Rows: `product_name`; Columns: `SUM(net_sales)`; Filter `product_name` > Top > By field > Top 10 by `SUM(net_sales)`. |
| **Discount vs Margin** | Columns: `Discount Band`; Rows: `Profit Margin`; Color: `Profit Status`. |
| **Segment / Channel** | Rows: `segment`; Columns: `SUM(net_sales)`; Color: `sales_channel` (stacked bar). |

## 4. Dashboard
1. **New Dashboard**, Size: **Fixed 1200 × 800** (Tableau Public renders this well).
2. Layout: title on top, a horizontal container with the 5 KPI sheets, then Sales Trend (wide), then a 2×2 grid of Category, Map, Top 10 Products, Discount vs Margin.
3. Add filters: `region`, `segment`, `year` → right-click each filter > **Apply to Worksheets > All Using This Data Source**.
4. Make the map and category chart act as filters: select the sheet > funnel icon (**Use as Filter**).
5. Add a short text box with 2 or 3 key insights (see README).

## 5. Publish to Tableau Public
1. **File > Save to Tableau Public As…**, sign in with your free account, name it `Retail Sales Dashboard`.
2. It opens in your browser at `https://public.tableau.com/app/profile/<your-name>/viz/...`.
3. In the viz settings, turn on **Allow access** for downloads if you like, and add a description and the GitHub link.
4. Put that public URL in your resume and README. (Workbooks saved to Tableau Public are public, which is fine here because the data is synthetic.)
