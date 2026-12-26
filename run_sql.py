"""Run one SQL query file, print the first rows and save all rows to results/.
Run: python run_sql.py sql/01_event_counts.sql"""
import csv, pathlib, sqlite3, sys

HERE = pathlib.Path(__file__).parent
if len(sys.argv) != 2:
    sys.exit("Usage: python run_sql.py sql/<file>.sql")
if not (HERE / "store.db").exists():
    sys.exit("store.db not found. Run load_data.py first.")
path = pathlib.Path(sys.argv[1])
con = sqlite3.connect(HERE / "store.db")
try:
    cur = con.execute(path.read_text(encoding="utf-8"))
except (sqlite3.Error, sqlite3.Warning) as e:
    sys.exit(f"SQL error: {e}")
if cur.description is None:
    sys.exit("No query found in this file yet. Write your SELECT under the notes.")
cols = [d[0] for d in cur.description]
rows = cur.fetchall()
print(" | ".join(cols))
for r in rows[:20]:
    print(" | ".join(str(v) for v in r))
out = HERE / "results" / f"{path.stem}.csv"
out.parent.mkdir(exist_ok=True)
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows([cols, *rows])
print(f"\n{len(rows):,} rows saved to results/{out.name}")
