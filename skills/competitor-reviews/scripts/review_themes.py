#!/usr/bin/env python3
"""Count what unhappy customers complain about, across competitors and your own store."""
import argparse
import csv
from collections import Counter, defaultdict

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("reviews_csv", help="columns: store, rating, theme (label each review yourself)")
p.add_argument("--mine", default="", help="your own store's name, if its reviews are in the file")
p.add_argument("--max-rating", type=float, default=3, help="highest rating that counts as unhappy")
a = p.parse_args()
with open(a.reviews_csv, encoding="utf-8-sig", newline="") as f:
    r = csv.DictReader(f)
    need = {"store", "rating", "theme"}
    if need - set(r.fieldnames or []):
        raise SystemExit("Missing columns: " + ", ".join(sorted(need - set(r.fieldnames or []))))
    rows, bad = [], 0
    for x in r:
        try:
            rows.append((x["store"].strip(), float(x["rating"]), (x["theme"] or "").strip().lower() or "not labelled"))
        except (ValueError, AttributeError):
            bad += 1
low = [x for x in rows if x[1] <= a.max_rating]
mine = a.mine.strip().lower()
them, us = [x for x in low if x[0].lower() != mine], [x for x in low if mine and x[0].lower() == mine]
if mine and not any(x[0].lower() == mine for x in rows):
    raise SystemExit(f"No reviews found for {a.mine}. Check the spelling.")
if not them:
    raise SystemExit("No unhappy competitor reviews in this file.")
stores = Counter(x[0] for x in them)
print(f"Reviews read: {len(rows):,}   Unhappy ({a.max_rating:g} stars or fewer): {len(them):,} about competitors" + (f", {len(us):,} about you" if mine else ""))
if bad:
    print(f"Left out, no rating: {bad}")
print("Competitors: " + ", ".join(f"{s} {n}" for s, n in stores.most_common()))
if len(them) < 50:
    print("WARNING: under 50 unhappy reviews. Read them all, and treat the shares as rough.")
# Average the stores' shares, so one heavily reviewed competitor can't decide the result.
theme, seen = defaultdict(float), defaultdict(set)
for s, _, t in them:
    theme[t] += 1 / stores[s] / len(stores)
    seen[t].add(s)
count, ours = Counter(x[2] for x in them), Counter(x[2] for x in us)
print(f"\n{'Complaint':<28}{'reviews':>8}{'share':>8}{'stores':>9}" + (f"{'you':>8}" if mine else ""))
for t in sorted(theme, key=lambda t: -theme[t])[:10]:
    you = f"{ours[t] / len(us):>8.0%}" if us else (f"{'-':>8}" if mine else "")
    print(f"  {t[:25]:<26}{count[t]:>8}{theme[t]:>8.0%}{str(len(seen[t])) + ' of ' + str(len(stores)):>9}{you}")
common = [t for t in sorted(theme, key=lambda t: -theme[t]) if len(seen[t]) >= 2 and t != "not labelled" and count[t] >= 5]
if us:
    safe = [t for t in common if ours[t] / len(us) <= theme[t] / 2]
    shared = [t for t in common if t not in safe]
    print("\nCommon for them, rare for you: " + (", ".join(safe[:3]) or "none"))
    print("Common for both, fix before you mention it: " + (", ".join(shared[:3]) or "none"))
else:
    print("\nCommon across competitors: " + (", ".join(common[:3]) or "none") + ". Add your own reviews to see which you can honestly use.")
