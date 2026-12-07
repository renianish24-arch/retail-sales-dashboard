# Resume entry

**Retail Sales Dashboard | SQL, Power BI, Tableau Public**  · GitHub: <link> · Tableau Public: <link> · Live app: <link>

- Cleaned and modelled 16.8K raw retail transactions in **SQL**, removing duplicates, standardising dates and labels, and handling missing values to produce a 16.7K-row analysis-ready dataset.
- Designed a **star schema** (1 fact, 3 dimension tables incl. a generated date table) and wrote analysis queries using **CTEs and window functions** (LAG, RANK, moving averages) for YoY growth, top products and customer ranking.
- Built an interactive **Power BI** dashboard with **DAX** measures (YoY %, YTD, profit margin, Top N) tracking $6.3M in sales across 4 regions and 4 categories.
- Published a companion **Tableau Public** dashboard and deployed a live **Streamlit** (Python, Plotly) web app with interactive filters and YoY KPIs.
- Found that discounts above 20% turn sales loss-making (-5.8% margin vs 26.5% at full price) and that Electronics drives 65% of revenue at the lowest margin (16.4%).

Short version (one line): *Built an end-to-end retail sales analysis: cleaned 16.8K records with SQL, modelled a star schema, and delivered interactive dashboards in Power BI (DAX) and Tableau Public revealing that deep discounts (>20%) were loss-making.*

# Likely interview questions
- **Why a star schema?** Faster, simpler DAX, one-to-many filters from dimensions to the fact table, and a proper date table for time intelligence.
- **Why mark a date table in Power BI?** Time-intelligence functions like `SAMEPERIODLASTYEAR` and `TOTALYTD` need a continuous, unique date column.
- **How did you handle missing ship dates?** Kept them as NULL rather than guessing, so `days_to_ship` averages ignore them instead of being distorted.
- **Measure vs calculated column?** Measures are evaluated at query time in the filter context (e.g. Total Sales); calculated columns are computed per row at refresh (e.g. Discount Band).
- **Why one flat table for Tableau?** Tableau Public works with files only, and a single pre-joined table avoids relationship setup; the join logic stays in SQL (`vw_sales_flat`).
- **`RANK` vs `ROW_NUMBER`?** `RANK` gives ties the same rank and skips numbers; `ROW_NUMBER` always gives unique numbers.
