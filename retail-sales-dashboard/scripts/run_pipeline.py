"""Run the whole SQL pipeline end to end with SQLite (built into Python, no install needed).

    python scripts/run_pipeline.py

1. creates retail_sales.db and loads data/raw/raw_sales.csv into raw_sales
2. runs sql/02..05 in order and prints the query results
3. exports the dashboard-ready tables to data/prepared/ (used by Power BI and Tableau)
"""
import csv, sqlite3, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
db = root / "retail_sales.db"
db.unlink(missing_ok=True)
con = sqlite3.connect(db)

def run_file(name, show=True):
    print(f"\n===== {name} =====")
    sql = (root / "sql" / name).read_text()
    for stmt in [s.strip() for s in sql.split(";")]:
        body = "\n".join(l for l in stmt.splitlines() if not l.strip().startswith("--")).strip()
        if not body:
            continue
        cur = con.execute(stmt)
        if show and body.upper().startswith(("SELECT", "WITH")) and cur.description:
            cols = [c[0] for c in cur.description]
            rows = cur.fetchall()
            print(" | ".join(cols))
            for r in rows[:40]:
                print(" | ".join(str(v) for v in r))
            if len(rows) > 40:
                print(f"... ({len(rows)} rows)")
            print()
    con.commit()

run_file("01_create_raw_table.sql", show=False)
with open(root / "data/raw/raw_sales.csv", newline="") as f:
    rdr = csv.reader(f); next(rdr)
    con.executemany(f"INSERT INTO raw_sales VALUES ({','.join('?'*19)})", rdr)
con.commit()

for f in ["02_data_quality_checks.sql", "03_clean_sales.sql", "04_star_schema.sql", "05_business_analysis.sql"]:
    run_file(f)

out = root / "data/prepared"
out.mkdir(parents=True, exist_ok=True)
for table in ["fact_sales", "dim_customer", "dim_product", "dim_date", "vw_sales_flat"]:
    cur = con.execute(f"SELECT * FROM {table}")
    name = "sales_flat_for_tableau" if table == "vw_sales_flat" else table
    with open(out / f"{name}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([c[0] for c in cur.description])
        w.writerows(cur)
    print(f"exported {name}.csv")
