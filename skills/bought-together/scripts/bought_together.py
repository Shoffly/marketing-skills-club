#!/usr/bin/env python3
"""Find products bought in the same order more often than chance would explain."""
import argparse
import csv
from collections import Counter
from itertools import combinations
from math import exp

from shopify_orders import load

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("orders_csv")
p.add_argument("--min-orders", type=int, default=10, help="fewest shared orders for a pair to count")
p.add_argument("--keep-variants", action="store_true", help="treat each size or colour as its own product")
p.add_argument("--out", default="bought-together.csv")
a = p.parse_args()

orders, skipped = load(a.orders_csv)
valid = {o["name"] for o in orders}


def product(name):
    # Shopify writes "Product - Variant". Drop the variant unless asked to keep it.
    return name if a.keep_variants or " - " not in name else name.rsplit(" - ", 1)[0].strip()


baskets, free = {}, set()
with open(a.orders_csv, encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        n, item = (row.get("Name") or "").strip(), (row.get("Lineitem name") or "").strip()
        if n not in valid or not item:
            continue
        # A free gift or sample is in the order because the store put it there.
        try:
            if float((row.get("Lineitem price") or "").replace(",", "")) == 0:
                free.add(item)
                continue
        except ValueError:
            pass
        baskets.setdefault(n, set()).add(product(item))

total = len(baskets)
if not total:
    raise SystemExit("No paid products found in this file.")
single, pairs = Counter(), Counter()
for items in baskets.values():
    single.update(items)
    pairs.update(combinations(sorted(items), 2))
multi = sum(len(i) > 1 for i in baskets.values())


def chance(seen, expected):
    """Probability of seeing this many shared orders or more by luck (Poisson)."""
    term = below = exp(-expected)
    for k in range(1, seen):
        term *= expected / k
        below += term
    return max(0.0, 1 - below)


rows = []
for (x, y), n in pairs.items():
    expected = single[x] * single[y] / total
    # Checking many pairs throws up lucky ones, so the bar rises with the count.
    if n < a.min_orders or n < 1.5 * expected or chance(n, expected) > 0.01 / len(pairs):
        continue
    lead, add = (x, y) if n / single[x] >= n / single[y] else (y, x)
    rows.append({"when_they_buy": lead, "they_also_buy": add, "orders_together": n,
                 "orders_with_first": single[lead], "share": round(n / single[lead], 3),
                 "expected_by_chance": round(expected, 1), "times_more_than_chance": round(n / expected, 1)})
rows.sort(key=lambda r: -(r["orders_together"] - r["expected_by_chance"]))

print(f"Orders used: {total:,}   Products: {len(single):,}   Orders with 2+ products: {multi:,} ({multi / total:.1%})")
for k, v in skipped.items():
    print(f"Left out, {k}: {v:,}")
if free:
    print(f"Left out, free items: {', '.join(sorted(free)[:5])}")
if multi < 50:
    print("WARNING: under 50 orders have two or more products. Treat any pair as a hint.")
print(f"\nPairs bought together more than chance explains: {len(rows)}")
for r in rows[:10]:
    print(f"  {r['when_they_buy'][:26]:<26} + {r['they_also_buy'][:26]:<26} {r['orders_together']:>5,} orders"
          f"  (chance: {r['expected_by_chance']:.0f})  {r['share']:.0%} of {r['when_they_buy'][:20]} orders")
if not rows:
    print("  None. Either people buy one thing at a time, or there isn't enough data yet.")
fields = ["when_they_buy", "they_also_buy", "orders_together", "orders_with_first", "share",
          "expected_by_chance", "times_more_than_chance"]
with open(a.out, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(f"\nSaved {len(rows)} pairs to {a.out}. It holds no customer details.")
