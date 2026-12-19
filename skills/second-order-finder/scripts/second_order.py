#!/usr/bin/env python3
"""Find when first-time buyers come back, and which first products bring them back."""
import argparse
import csv
from collections import defaultdict
from statistics import quantiles

from shopify_orders import by_customer, day, load

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("orders_csv")
p.add_argument("--today", type=day, help="YYYY-MM-DD. Default: date of the newest order")
p.add_argument("--window", type=int, default=90, help="days allowed for a second order")
p.add_argument("--min-buyers", type=int, default=30, help="smallest group to report for a product")
p.add_argument("--out", default="ready-for-second-order.csv")
a = p.parse_args()

orders, skipped = load(a.orders_csv)
today = a.today or orders[-1]["date"]
orders = [o for o in orders if o["date"] <= today]
if not orders:
    raise SystemExit("There are no orders on or before that date.")
people = by_customer(orders)

# Only judge customers who have had the full window to come back. Counting
# last week's buyers as "didn't return" would make the rate look worse.
judged, back, waits = 0, 0, []
product = defaultdict(lambda: [0, 0])
one_time = []
for email, os in people.items():
    first = os[0]
    later = [o for o in os if o["date"] > first["date"]]
    age = (today - first["date"]).days
    if not later:
        one_time.append((email, os, age))
    if age < a.window:
        continue
    wait = (later[0]["date"] - first["date"]).days if later else None
    returned = wait is not None and wait <= a.window
    judged += 1
    back += returned
    if returned:
        waits.append(wait)
    for item in first["items"]:
        product[item][0] += 1
        product[item][1] += returned

print(f"Orders used: {len(orders):,}   Customers: {len(people):,}   Period: {orders[0]['date']} to {today}")
for name, n in skipped.items():
    print(f"Left out, {name}: {n:,}")
if not judged:
    raise SystemExit(f"Nobody's first order is {a.window}+ days old yet. Export a longer period.")
print(f"First-time buyers with a full {a.window} days to return: {judged:,}")
print(f"Came back within {a.window} days: {back:,} ({back / judged:.1%})")
if len(waits) < 20:
    raise SystemExit("Fewer than 20 people came back, too few to suggest timing.")

q1, q2, q3 = (round(x) for x in quantiles(waits, n=4))
print(f"\nOf those who came back: a quarter by day {q1}, half by day {q2}, three quarters by day {q3}")
print(f"Suggested test: first message on day {q1}, follow-up on day {q3}")

print(f"\nFirst product and share who came back (at least {a.min_buyers} first-time buyers)")
table = sorted(((r / n, n, r, i) for i, (n, r) in product.items() if n >= a.min_buyers), reverse=True)
for rate, n, r, item in table:
    print(f"  {item[:42]:<42} {n:>5,} buyers  {rate:>6.1%} came back")
small = sum(n < a.min_buyers for n, _ in product.values())
if small:
    print(f"  ({small} products left out: too few buyers to judge)")

ready = [(e, os, age) for e, os, age in one_time if q1 <= age <= q3]
with open(a.out, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["email", "days_since_first_order", "first_products", "accepts_marketing"])
    for e, os, age in sorted(ready, key=lambda x: -x[2]):
        w.writerow([e, age, "; ".join(os[0]["items"]), "yes" if os[-1]["marketing"] else "no"])
ok = sum(os[-1]["marketing"] for _, os, _ in ready)
print(f"\nOne-time buyers between day {q1} and day {q3} now: {len(ready):,} ({ok:,} accept marketing)")
print(f"Saved to {a.out}")
