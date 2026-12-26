"""Run the whole project in order. Takes two to three minutes."""
import glob
import subprocess
import sys

steps = [["load_data.py"]] + [["run_sql.py", f] for f in sorted(glob.glob("sql/*.sql"))]
steps += [["ab_test.py"], ["check_with_pandas.py"], ["make_dashboard.py"]]
for step in steps:
    print(f"\n=== {' '.join(step)}", flush=True)
    subprocess.run([sys.executable, *step], check=True)
print("\nDone. Open dashboard/index.html in a browser.")
