"""Work the main numbers out again in Pandas, from the raw files, and compare with the SQL results."""
import csv
import sys
import zipfile

import pandas as pd

with zipfile.ZipFile("data/store_data.zip") as z:
    events = pd.read_csv(z.open("events.csv")).drop_duplicates()
    stock = pd.read_csv(z.open("availability.csv"))


def sql(name):
    with open(f"results/{name}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


checks = []


def check(label, mine, theirs, tolerance=0.0):
    checks.append((label, float(mine), float(theirs), abs(float(mine) - float(theirs)) <= tolerance))


for row in sql("01_event_counts"):
    part = events[events.event == row["event"]]
    check(f"{row['event']}: events", len(part), row["events"])
    check(f"{row['event']}: visitors", part.visitorid.nunique(), row["visitors"])

# Latest stock record at or before each event
stock = stock.drop_duplicates(["itemid", "timestamp"], keep="last").sort_values("timestamp")
events = pd.merge_asof(events.sort_values("timestamp"), stock, on="timestamp", by="itemid")

key = ["visitorid", "itemid"]
views = events[events.event == "view"].drop_duplicates(key).set_index(key)[["timestamp", "available"]]
views.columns = ["viewed", "stock"]
carts = events[events.event == "addtocart"].drop_duplicates(key).set_index(key).timestamp.rename("carted")
sales = events[events.event == "transaction"][[*key, "timestamp"]].merge(carts.reset_index(), on=key)
sales = sales[sales.timestamp >= sales.carted].groupby(key).timestamp.min().rename("bought")
table = views.join(carts, how="outer").join(sales, how="left").reset_index()
table["added"] = table.carted >= table.viewed

f = sql("02_visitor_funnel")
check("Funnel: viewed", table[table.viewed.notna()].visitorid.nunique(), f[0]["visitors"])
check("Funnel: added to cart", table[table.added].visitorid.nunique(), f[1]["visitors"])
check("Funnel: bought", table[table.added & table.bought.notna()].visitorid.nunique(), f[2]["visitors"])

seen = table[table.viewed.notna()]
label = seen.stock.map({1: "In stock", 0: "Out of stock"}).fillna("Not known")
for row in sql("03_stock_and_carts"):
    part = seen[label == row["stock"]]
    check(f"{row['stock']}: products viewed", len(part), row["products_viewed"])
    check(f"{row['stock']}: cart rate %", part.added.mean() * 100, row["cart_rate_pct"], 0.0051)

g = seen[seen.stock.notna()].groupby(["itemid", "stock"]).added.agg(["size", "sum"]).unstack(fill_value=0)
g = g[(g["size"][1] >= 20) & (g["size"][0] >= 20)]
r = sql("04_same_product_check")[0]
check("Same products: how many", len(g), r["products"])
check("Same products: in stock %", g["sum"][1].sum() / g["size"][1].sum() * 100, r["cart_rate_in_stock_pct"], 0.0051)
check("Same products: out of stock %", g["sum"][0].sum() / g["size"][0].sum() * 100, r["cart_rate_out_of_stock_pct"], 0.0051)
check("Same products: expected %", (g["sum"][1] / g["size"][1] * g["size"][0]).sum() / g["size"][0].sum() * 100,
      r["expected_if_in_stock_pct"], 0.0051)

minutes = ((table.bought - table.carted) / 60000).dropna()
for row, limit in zip(sql("05_time_to_purchase"), [15, 60, 1440, float("inf")]):
    check(f"Bought by: {row['time_to_buy'][3:].lower()} %", (minutes <= limit).mean() * 100, row["running_pct"], 0.0501)

events["day"] = events.timestamp // 86_400_000
v = events.groupby("visitorid").agg(days=("day", "nunique"))
v["bought"] = v.index.isin(events.visitorid[events.event == "transaction"])
for row in sql("06_new_vs_returning"):
    part = v[(v.days == 1) == (row["visitor_type"] == "One day only")]
    check(f"{row['visitor_type']}: visitors", len(part), row["visitors"])
    check(f"{row['visitor_type']}: bought %", part.bought.mean() * 100, row["bought_pct"], 0.0051)

cart_rows = table[table.carted.notna()]
hour = (cart_rows.carted // 3_600_000 % 24).astype(int)
rate = cart_rows.bought.notna().groupby(hour).mean() * 100
for row in sql("07_funnel_by_hour"):
    check(f"Hour {row['hour_utc']}: bought %", rate[int(row["hour_utc"])], row["bought_pct"], 0.0501)

a, b = sql("08_test_baselines")
start = events[(events.event == "view") & (events.available == 0)].groupby("visitorid").timestamp.min()
first_cart_items = cart_rows.assign(start=cart_rows.visitorid.map(start))
check("Test A: visitors", len(start), a["visitors"])
check("Test A: successes", first_cart_items[first_cart_items.carted >= first_cart_items.start].visitorid.nunique(), a["successes"])
check("Test B: visitors", cart_rows.visitorid.nunique(), b["visitors"])
check("Test B: successes", cart_rows[cart_rows.bought.notna()].visitorid.nunique(), b["successes"])

for name, mine, theirs, ok in checks:
    print(f"{'OK  ' if ok else 'DIFF'} {name:<42} pandas {mine:>13,.2f}   sql {theirs:>13,.2f}")
bad = sum(not c[3] for c in checks)
print(f"\n{len(checks) - bad} of {len(checks)} numbers match.")
sys.exit(1 if bad else 0)
