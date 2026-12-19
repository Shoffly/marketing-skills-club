#!/usr/bin/env python3
"""Compare the ads competitors keep running with the ones they just started."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("ads_csv", help="columns: brand, started (YYYY-MM-DD), format, hook, offer")
p.add_argument("--today", type=date.fromisoformat, default=date.today())
p.add_argument("--long", type=int, default=45, help="days running to count as long-running")
a = p.parse_args()
with open(a.ads_csv, encoding="utf-8-sig", newline="") as f:
    r = csv.DictReader(f)
    need = {"brand", "started", "format", "hook", "offer"}
    if need - set(r.fieldnames or []):
        raise SystemExit("Missing columns: " + ", ".join(sorted(need - set(r.fieldnames or []))))
    rows, bad = [], 0
    for x in r:
        try:
            x["days"] = (a.today - date.fromisoformat(x["started"].strip())).days
        except (ValueError, AttributeError):
            bad += 1
            continue
        if x["days"] < 0:
            bad += 1
            continue
        rows.append({k: (v.strip().lower() if k in ("format", "hook", "offer") else v) for k, v in x.items() if k})
if not rows:
    raise SystemExit("No ads with a readable start date.")
old, new = [x for x in rows if x["days"] >= a.long], [x for x in rows if x["days"] < a.long]
brands = Counter(x["brand"].strip() for x in rows)
print(f"Ads: {len(rows)}   Brands: {', '.join(f'{b} {n}' for b, n in brands.most_common())}")
if bad:
    print(f"Left out, no usable start date: {bad}")
print(f"Running {a.long}+ days: {len(old)}   Newer: {len(new)}")
if len(old) < 10 or len(new) < 10:
    print("WARNING: fewer than 10 ads in one group. Treat the differences as hints.")
for k in ("hook", "offer", "format"):
    print(f"\n{k.capitalize():<30}{'long-running':>14}{'newer':>9}{'brands':>9}")
    where = defaultdict(set)
    for x in rows:
        where[x[k] or "not labelled"].add(x["brand"])
    c_old, c_new = Counter(x[k] or "not labelled" for x in old), Counter(x[k] or "not labelled" for x in new)
    for v in sorted(where, key=lambda v: (-c_old[v], -c_new[v], v))[:6]:
        pct = lambda c, n: f"{c[v] / n:.0%}" if n else "-"
        print(f"  {v[:27]:<28}{pct(c_old, len(old)):>14}{pct(c_new, len(new)):>9}{len(where[v]):>9}")
print("\nLongest running")
for x in sorted(rows, key=lambda x: -x["days"])[:5]:
    print(f"  {x['days']:>4} days  {x['brand'][:18]:<18} {x['hook'][:26]:<26} {x['offer'][:20]}")
