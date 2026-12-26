"""Prepare the dashboard data.

1. powerbi/data/*.csv     tables for Power BI
2. dashboard/index.html   the web dashboard, with grouped data stored inside the page
"""
import csv
import json
import os
import sqlite3

con = sqlite3.connect("store.db")


def result(name):
    with open(f"results/{name}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(name, header, data):
    count = 0
    with open(f"powerbi/data/{name}.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in data:
            writer.writerow(row)
            count += 1
    print(f"powerbi/data/{name}.csv: {count:,} rows")


MINUTES = "(JULIANDAY(bought_at) - JULIANDAY(carted_at)) * 1440"
TIME_GROUP = f"""CASE WHEN bought_at IS NULL THEN 0 WHEN {MINUTES} <= 15 THEN 1
                      WHEN {MINUTES} <= 60 THEN 2 WHEN {MINUTES} <= 1440 THEN 3 ELSE 4 END"""

same = result("04_same_product_check")[0]
same_rows = [["In stock", float(same["cart_rate_in_stock_pct"]) / 100],
             ["Out of stock", float(same["cart_rate_out_of_stock_pct"]) / 100]]

# ---------- 1. Power BI tables ----------
os.makedirs("powerbi/data", exist_ok=True)
names = {0: "", 1: "Within 15 minutes", 2: "15 to 60 minutes", 3: "1 to 24 hours", 4: "More than a day"}
save("visitor_products",
     ["visitor_id", "first_date", "stock", "viewed", "added_after_view", "in_cart", "bought", "cart_hour",
      "time_to_buy", "time_order"],
     ((*r[:8], names[r[8]], r[8]) for r in con.execute(f"""
        SELECT visitor_id, DATE(first_time),
               CASE in_stock WHEN 1 THEN 'In stock' WHEN 0 THEN 'Out of stock' ELSE 'Not known' END,
               viewed_at IS NOT NULL, COALESCE(carted_at >= viewed_at, 0), carted_at IS NOT NULL,
               bought_at IS NOT NULL, CAST(STRFTIME('%H', carted_at) AS INT), {TIME_GROUP}
        FROM visitor_items""")))
save("same_product", ["stock", "cart_rate"], same_rows)

# ---------- 2. Web dashboard ----------
# Visitors cannot be added up across months (one person can visit in two), so count each period separately.
MONTH = "SUBSTR(first_time, 1, 7)"
periods = {"": {"views": {}, "carts": {}, "hours": [[0, 0] for _ in range(24)], "times": [0] * 5}}
months = [m for (m,) in con.execute(f"SELECT DISTINCT {MONTH} FROM visitor_items ORDER BY 1")]
for m in months:
    periods[m] = {"views": {}, "carts": {}, "hours": [[0, 0] for _ in range(24)], "times": [0] * 5}

FUNNEL = """COUNT(DISTINCT CASE WHEN viewed_at IS NOT NULL THEN visitor_id END),
            COUNT(DISTINCT CASE WHEN carted_at >= viewed_at THEN visitor_id END),
            COUNT(DISTINCT CASE WHEN carted_at >= viewed_at AND bought_at IS NOT NULL THEN visitor_id END)"""
periods[""]["funnel"] = con.execute(f"SELECT {FUNNEL} FROM visitor_items").fetchone()
for m, *counts in con.execute(f"SELECT {MONTH}, {FUNNEL} FROM visitor_items GROUP BY 1"):
    periods[m]["funnel"] = counts

for m, stock, views, carts in con.execute(f"""
        SELECT {MONTH}, COALESCE(in_stock, 2), COUNT(*), TOTAL(carted_at >= viewed_at)
        FROM visitor_items WHERE viewed_at IS NOT NULL GROUP BY 1, 2"""):
    for p in ("", m):
        periods[p]["views"][stock] = periods[p]["views"].get(stock, 0) + views
        periods[p]["carts"][stock] = periods[p]["carts"].get(stock, 0) + int(carts)

for m, hour, group, n in con.execute(f"""
        SELECT {MONTH}, CAST(STRFTIME('%H', carted_at) AS INT), {TIME_GROUP}, COUNT(*)
        FROM visitor_items WHERE carted_at IS NOT NULL GROUP BY 1, 2, 3"""):
    for p in ("", m):
        periods[p]["hours"][hour][0] += n
        periods[p]["hours"][hour][1] += n if group else 0
        periods[p]["times"][group] += n
con.close()

data = {
    "periods": periods,
    "same": same_rows,
    "products": int(same["products"]),
    "visitors": [[r["visitor_type"], int(r["visitors"]), float(r["bought_pct"]), float(r["added_to_cart_pct"]),
                  float(r["share_of_buyers_pct"])] for r in result("06_new_vs_returning")],
    "tests": [[int(r["visitors"]), int(r["successes"]), float(r["new_visitors_per_day"])]
              for r in result("08_test_baselines")],
}
with open("dashboard/template.html", encoding="utf-8") as f:
    page = f.read()
assert page.count("/*DATA*/") == 1
page = page.replace("/*DATA*/", json.dumps(data, separators=(",", ":")))
with open("dashboard/index.html", "w", encoding="utf-8") as f:
    f.write(page)
print(f"dashboard/index.html: {len(page) / 1024:,.0f} KB")
