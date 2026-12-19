#!/usr/bin/env python3
"""Find repeat customers who are late against their own buying rhythm."""
import argparse
import csv
from statistics import median

from shopify_orders import by_customer, day, load

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("orders_csv")
p.add_argument("--today", type=day, help="YYYY-MM-DD. Default: date of the newest order")
p.add_argument("--out", default="customers-about-to-leave.csv")
a = p.parse_args()

orders, skipped = load(a.orders_csv)
today = a.today or orders[-1]["date"]
orders = [o for o in orders if o["date"] <= today]
if not orders:
    raise SystemExit("There are no orders on or before that date.")
people = by_customer(orders)
history = (today - orders[0]["date"]).days


def gaps(os):
    days = sorted({o["date"] for o in os})
    return [(b - c).days for c, b in zip(days, days[1:])]


all_gaps = [g for os in people.values() for g in gaps(os)]
if not all_gaps:
    raise SystemExit("Nobody in this file has bought on two different days, so there is no rhythm to measure.")
store_gap = median(all_gaps)

rows = []
for email, os in people.items():
    g = gaps(os)
    if not g:
        continue
    # Two gaps or more: use the customer's own rhythm. One gap is not a
    # pattern, so average it with the store's typical gap.
    usual = max(7, median(g) if len(g) >= 2 else (g[0] + store_gap) / 2)
    away = (today - os[-1]["date"]).days
    late = away / usual
    group = "on time" if late < 1.5 else "slipping" if late <= 3 else "gone quiet"
    rows.append({
        "email": email, "group": group, "orders": len(os),
        "spent": round(sum(o["total"] for o in os), 2),
        "usual_gap_days": round(usual), "days_since_last_order": away,
        "times_late": round(late, 1),
        "rhythm_from": "own history" if len(g) >= 2 else "own + store average",
        "accepts_marketing": "yes" if os[-1]["marketing"] else "no",
        "last_bought": "; ".join(os[-1]["items"]),
    })

order = {"slipping": 0, "gone quiet": 1, "on time": 2}
rows.sort(key=lambda r: (order[r["group"]], -r["spent"]))
late_rows = [r for r in rows if r["group"] != "on time"]
with open(a.out, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(late_rows)

cur = orders[-1]["currency"]
print(f"Orders used: {len(orders):,}   Customers: {len(people):,}   Repeat customers: {len(rows):,}")
print(f"Period: {orders[0]['date']} to {today} ({history} days)")
print(f"Typical gap between orders: {store_gap:g} days")
for name, n in skipped.items():
    print(f"Left out, {name}: {n:,}")
if history < 180:
    print("WARNING: under 180 days of orders. Slow buyers will be missed. Export at least 12 months.")
print()
for g in ("on time", "slipping", "gone quiet"):
    m = [r for r in rows if r["group"] == g]
    print(f"{g:<11}{len(m):>6,} customers   {sum(r['spent'] for r in m):>12,.0f} {cur} spent so far"
          f"   {sum(r['accepts_marketing'] == 'yes' for r in m):>5,} accept marketing")
print("\nTop 10 slipping, by past spend (full addresses are only in the CSV)")
for r in [r for r in rows if r["group"] == "slipping"][:10]:
    print(f"  {r['email'][:2]}***  spent {r['spent']:>8,.0f}  usually every {r['usual_gap_days']:>3} days"
          f"  now {r['days_since_last_order']:>3} days  last: {r['last_bought'][:40]}")
print(f"\nSaved {len(late_rows):,} customers to {a.out}")
