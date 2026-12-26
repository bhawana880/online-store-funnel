"""Load data/store_data.zip into store.db (SQLite) and build the tables the queries use.

events          one row per event, with the stock status of the product at that moment
visitor_items   one row per visitor and product: viewed, added to cart, bought
All times are in UTC.
"""
import csv
import io
import pathlib
import sqlite3
import sys
import zipfile
from datetime import datetime, timedelta

SOURCE = "data/store_data.zip"
START = datetime(1970, 1, 1)


def to_text(ms):
    return (START + timedelta(milliseconds=int(ms))).isoformat(" ", "milliseconds")


def read(name):
    with zipfile.ZipFile(SOURCE) as z, z.open(name) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))


if not pathlib.Path(SOURCE).exists():
    sys.exit(f"{SOURCE} not found. See data/README.md.")

con = sqlite3.connect("store.db")
con.executescript("""
PRAGMA journal_mode = OFF; PRAGMA synchronous = OFF; PRAGMA cache_size = -400000;
DROP TABLE IF EXISTS raw_events; DROP TABLE IF EXISTS stock;
DROP TABLE IF EXISTS events; DROP TABLE IF EXISTS visitor_items;
CREATE TABLE raw_events (event_time TEXT, visitor_id INT, event TEXT, item_id INT, order_id INT);
CREATE TABLE stock (item_id INT, from_time TEXT, in_stock INT, PRIMARY KEY (item_id, from_time)) WITHOUT ROWID;
""")
con.executemany("INSERT INTO raw_events VALUES (?,?,?,?,?)",
                ((to_text(r["timestamp"]), int(r["visitorid"]), r["event"], int(r["itemid"]),
                  int(r["transactionid"]) if r["transactionid"] else None) for r in read("events.csv")))
con.executemany("INSERT OR REPLACE INTO stock VALUES (?,?,?)",
                ((int(r["itemid"]), to_text(r["timestamp"]), int(r["available"])) for r in read("availability.csv")))

con.executescript("""
-- DISTINCT removes 460 exact duplicate rows.
-- The stock status is the latest record at or before the event. It is NULL if there is none yet.
CREATE TABLE events AS
SELECT e.*, (SELECT in_stock FROM stock s
             WHERE s.item_id = e.item_id AND s.from_time <= e.event_time
             ORDER BY s.from_time DESC LIMIT 1) AS in_stock
FROM (SELECT DISTINCT * FROM raw_events) e;

CREATE TABLE visitor_items AS
WITH firsts AS (
    SELECT visitor_id, item_id,
           MIN(event_time)                                      AS first_time,
           MIN(CASE WHEN event = 'view' THEN event_time END)      AS viewed_at,
           MIN(CASE WHEN event = 'addtocart' THEN event_time END) AS carted_at
    FROM events
    GROUP BY visitor_id, item_id
),
bought AS (
    -- the first purchase at or after the first cart add
    SELECT f.visitor_id, f.item_id, MIN(e.event_time) AS bought_at
    FROM firsts f
    JOIN events e ON e.visitor_id = f.visitor_id AND e.item_id = f.item_id
                 AND e.event = 'transaction' AND e.event_time >= f.carted_at
    GROUP BY f.visitor_id, f.item_id
),
stock_at_view AS (
    SELECT visitor_id, item_id, MIN(event_time), in_stock
    FROM events WHERE event = 'view'
    GROUP BY visitor_id, item_id
)
SELECT f.*, b.bought_at, s.in_stock
FROM firsts f
LEFT JOIN bought b USING (visitor_id, item_id)
LEFT JOIN stock_at_view s USING (visitor_id, item_id);

DROP TABLE raw_events;
CREATE INDEX ix_visitor ON visitor_items (visitor_id);
""")
con.commit()
for table in ("events", "stock", "visitor_items"):
    print(f"{table:14} {con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]:>10,} rows")
con.close()
