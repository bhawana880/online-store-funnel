"""How many visitors does each A/B test need, and how many days would it take?

Uses the starting rates from sql/08_test_baselines.sql. 5% significance (two-sided), 80% power.
"""
import csv
from math import ceil, sqrt


def sample_size(p1, p2, z_alpha=1.96, z_power=0.8416):
    """Visitors needed in EACH group to detect a change from rate p1 to rate p2."""
    p = (p1 + p2) / 2
    top = z_alpha * sqrt(2 * p * (1 - p)) + z_power * sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return ceil((top / (p2 - p1)) ** 2)


if __name__ == "__main__":
    with open("results/08_test_baselines.csv", encoding="utf-8-sig", newline="") as f:
        a, b = csv.DictReader(f)
    plans = [(a, "20% more", lambda p: p * 1.2), (b, "2 points more", lambda p: p + 0.02)]
    rows = []
    for test, goal, target in plans:
        p1 = int(test["successes"]) / int(test["visitors"])
        p2 = target(p1)
        n = sample_size(p1, p2)
        days = ceil(2 * n / float(test["new_visitors_per_day"]))
        rows.append([test["test"], goal, round(100 * p1, 2), round(100 * p2, 2), n, days])
        print(f"{test['test']}: {p1:.2%} to {p2:.2%} needs {n:,} visitors per group, about {days} days")
    with open("results/ab_test.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([["test", "goal", "rate_now_pct", "target_pct", "visitors_per_group", "days"], *rows])
