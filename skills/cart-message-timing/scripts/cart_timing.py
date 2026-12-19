#!/usr/bin/env python3
"""See how quickly people who leave a checkout come back by themselves."""
import argparse
import csv
from collections import defaultdict
from datetime import datetime, timedelta, timezone

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("checkouts_csv", help="abandoned checkouts, with Email and Created at columns")
p.add_argument("orders_csv", help="orders from the same dates or later")
p.add_argument("--days", type=int, default=7, help="how long to wait for someone to return")
a = p.parse_args()
WINDOW = timedelta(days=a.days)


def when(v):
    v = (v or "").strip().replace(" UTC", " +0000")
    for f in ("%Y-%m-%d %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M:%S"):
        try:
            d = datetime.strptime(v, f)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return None


def read(path, what):
    with open(path, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        have = {(c or "").strip().lower(): c for c in r.fieldnames or []}
        if "email" not in have or "created at" not in have:
            raise SystemExit(f"The {what} file needs the columns Email and Created at.")
        cancelled = next((have[c] for c in ("cancelled at", "canceled at") if c in have), None)
        out = defaultdict(set)
        for row in r:
            e, d = (row[have["email"]] or "").strip().lower(), when(row[have["created at"]])
            if e and d and not (cancelled and (row[cancelled] or "").strip()):
                out[e].add(d)
    if not out:
        raise SystemExit(f"No rows with an email and a date in the {what} file.")
    return {e: sorted(d) for e, d in out.items()}


left, bought = read(a.checkouts_csv, "checkouts"), read(a.orders_csv, "orders")
last_order = max(d[-1] for d in bought.values())
first_order = min(d[0] for d in bought.values())
waits, total, early, outside = [], 0, 0, 0
for email, times in left.items():
    visits = []
    for d in times:  # several tries within a day are one visit; count from the last try
        if visits and d - visits[-1] < timedelta(days=1):
            visits[-1] = d
        else:
            visits.append(d)
    for d in visits:
        if d < first_order:
            outside += 1
        elif last_order - d < WINDOW:
            early += 1
        else:
            total += 1
            back = next((o for o in bought.get(email, []) if d <= o <= d + WINDOW), None)
            if back:
                waits.append((back - d).total_seconds() / 3600)

print(f"Checkouts left, with a full {a.days} days to return: {total:,}")
if early:
    print(f"Left out, too recent to judge: {early:,}")
if outside:
    print(f"Left out, before the first order in the file: {outside:,}")
if not total:
    raise SystemExit("Nothing to measure. Export orders that run at least a week past the checkouts.")
print(f"Came back and bought: {len(waits):,} ({len(waits) / total:.1%})")
if len(waits) < 30:
    raise SystemExit("Fewer than 30 people came back, too few to suggest a time. Try a longer period.")
print("\nOf the people who came back, how many had already returned")
marks = [1, 4, 12, 24, 48, 72]
share = {h: sum(w <= h for w in waits) / len(waits) for h in marks}
for h in marks:
    print(f"  after {h:>2} hour{' ' if h == 1 else 's'}  {share[h]:>4.0%}  {'#' * round(share[h] * 30)}")
first = next((h for h in marks if share[h] >= .5), 24)
other = {1: 4, 4: 1, 12: 4, 24: 4, 48: 24, 72: 24}[first]
print(f"\nBy {first} hour{'' if first == 1 else 's'}, at least half of them had returned without waiting longer.")
print(f"Suggested test: send the first message after {first} hour{'' if first == 1 else 's'} to one half, and after {other} hour{'' if other == 1 else 's'} to the other.")
