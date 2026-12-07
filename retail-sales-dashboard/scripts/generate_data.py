"""Generate a synthetic retail sales dataset (2023-2025) with some realistic mess
(duplicates, inconsistent casing, blank values) so the SQL cleaning step has work to do."""
import csv, random, datetime as dt, os, sys

random.seed(42)
out = sys.argv[1] if len(sys.argv) > 1 else "data/raw/raw_sales.csv"

regions = {
    "North": [("New York","New York"),("Boston","Massachusetts"),("Philadelphia","Pennsylvania"),("Buffalo","New York")],
    "South": [("Houston","Texas"),("Atlanta","Georgia"),("Miami","Florida"),("Dallas","Texas")],
    "East":  [("Charlotte","North Carolina"),("Baltimore","Maryland"),("Richmond","Virginia"),("Newark","New Jersey")],
    "West":  [("Los Angeles","California"),("Seattle","Washington"),("Denver","Colorado"),("San Diego","California")],
}
region_weight = {"North":0.28,"South":0.26,"East":0.2,"West":0.26}
segments = [("Consumer",0.52),("Corporate",0.3),("Home Office",0.18)]
channels = [("In-Store",0.55),("Online",0.45)]
pay = ["Credit Card","Debit Card","Cash","UPI/Wallet"]

catalog = {
 "Electronics": {"Phones":[("Smartphone X",699),("Smartphone Lite",349),("Phone Case",19)],
                 "Computers":[("Laptop Pro 14",1299),("Laptop Air 13",899),("Wireless Mouse",29)],
                 "Audio":[("Noise-Cancel Headphones",249),("Bluetooth Speaker",79),("Earbuds",59)]},
 "Furniture":   {"Chairs":[("Ergonomic Chair",329),("Dining Chair",89)],
                 "Tables":[("Standing Desk",549),("Coffee Table",159)],
                 "Storage":[("Bookshelf",129),("Filing Cabinet",179)]},
 "Office Supplies":{"Paper":[("Printer Paper (500)",9),("Notebook Pack",12)],
                 "Binders":[("Ring Binder",6),("Binder Set",18)],
                 "Art":[("Marker Set",14),("Sketch Pad",11)]},
 "Clothing":    {"Men":[("Men's Jacket",119),("Men's T-Shirt",22)],
                 "Women":[("Women's Dress",79),("Women's Sneakers",95)],
                 "Accessories":[("Backpack",65),("Sunglasses",45)]},
}
margin = {"Electronics":0.22,"Furniture":0.30,"Office Supplies":0.45,"Clothing":0.50}
products = []
pid = 1000
for cat, subs in catalog.items():
    for sub, items in subs.items():
        for name, price in items:
            pid += 1
            products.append((f"P{pid}", name, cat, sub, price))

first = ["James","Mary","Robert","Patricia","John","Jennifer","Michael","Linda","David","Elizabeth","Priya","Arjun","Wei","Sofia","Carlos","Aisha","Omar","Emma","Liam","Noah"]
last = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Patel","Kumar","Chen","Lopez","Khan","Nguyen","Wilson","Taylor"]
customers = []
for i in range(1, 801):
    reg = random.choices(list(region_weight), weights=region_weight.values())[0]
    city, state = random.choice(regions[reg])
    seg = random.choices([s for s,_ in segments], weights=[w for _,w in segments])[0]
    customers.append((f"C{10000+i}", f"{random.choice(first)} {random.choice(last)}", seg, reg, state, city))

def season(d):  # holiday peak + mild growth year over year
    m = {1:0.8,2:0.75,3:0.9,4:0.95,5:1.0,6:1.0,7:1.05,8:1.1,9:0.95,10:1.05,11:1.35,12:1.6}[d.month]
    return m * {2023:1.0,2024:1.12,2025:1.21}[d.year]

rows = []
start, end = dt.date(2023,1,1), dt.date(2025,12,31)
order_no = 100000
d = start
while d <= end:
    n_orders = int(random.gauss(9, 2) * season(d))
    for _ in range(max(n_orders, 1)):
        order_no += 1
        cust = random.choice(customers)
        ch = random.choices([c for c,_ in channels], weights=[w for _,w in channels])[0]
        ship = d + dt.timedelta(days=0 if ch == "In-Store" else random.randint(1, 6))
        pm = random.choice(pay)
        for _ in range(random.choices([1,2,3],[0.6,0.3,0.1])[0]):
            p = random.choice(products)
            qty = random.choices([1,2,3,4,5],[0.5,0.25,0.12,0.08,0.05])[0]
            disc = random.choices([0,0.05,0.1,0.2,0.3],[0.55,0.15,0.15,0.1,0.05])[0]
            if d.month in (11,12) and random.random() < 0.3: disc = max(disc, 0.15)
            unit_cost = round(p[4] * (1 - margin[p[2]]) * random.uniform(0.95, 1.05), 2)
            rows.append([f"ORD-{order_no}", d.isoformat(), ship.isoformat(), cust[0], cust[1], cust[2],
                         cust[3], cust[4], cust[5], p[0], p[1], p[2], p[3], ch, pm,
                         qty, p[4], disc, unit_cost])
    d += dt.timedelta(days=1)

# --- inject realistic data quality issues ---
for r in random.sample(rows, 300): r[11] = r[11].upper()          # category casing
for r in random.sample(rows, 200): r[6] = " " + r[6].lower() + " " # region spaces/casing
for r in random.sample(rows, 150): r[2] = ""                       # missing ship date
for r in random.sample(rows, 80):  r[17] = ""                      # missing discount
for r in random.sample(rows, 25):  r[15] = 0                       # bad quantity
for r in random.sample(rows, 60):
    a, b, c = r[1].split("-"); r[1] = f"{b}/{c}/{a}"               # mixed date format MM/DD/YYYY
rows += [list(r) for r in random.sample(rows, 120)]                # exact duplicates
random.shuffle(rows)

hdr = ["order_id","order_date","ship_date","customer_id","customer_name","segment","region","state","city",
       "product_id","product_name","category","sub_category","sales_channel","payment_method",
       "quantity","unit_price","discount","unit_cost"]
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
print(f"wrote {len(rows)} rows to {out}")
