#!/usr/bin/env python3
"""Find searches where a site is close to the top of Google, from a Search Console export."""
import argparse
import csv
import io
import re
import zipfile
from statistics import median

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("export", help="the Search Console export: the .zip, or Queries.csv from inside it")
p.add_argument("--brand", default="", help='your store name and spellings, to leave out: "Name|اسم"')
p.add_argument("--min-impressions", type=int, default=50)
p.add_argument("--out", default="almost-ranking.csv")
a = p.parse_args()


def text():
    if not zipfile.is_zipfile(a.export):
        with open(a.export, encoding="utf-8-sig", newline="") as f:
            return f.read()
    with zipfile.ZipFile(a.export) as z:
        # File names follow the account's language, so fall back to the contents.
        names = [n for n in z.namelist() if n.lower().endswith(".csv")]
        names.sort(key=lambda n: "quer" not in n.lower())
        for n in names:
            t = z.read(n).decode("utf-8-sig")
            rows = list(csv.reader(io.StringIO(t)))
            if len(rows) > 1 and len(rows[0]) == 5 and not rows[1][0].startswith("http") and "quer" in (n + rows[0][0]).lower():
                return t
    raise SystemExit("No list of searches found. Unzip it and pass the queries CSV.")


def num(v):
    return float(re.sub(r"[%\s]", "", v).replace(",", "") or 0)


table = list(csv.reader(io.StringIO(text())))
if len(table) < 2 or len(table[0]) < 5:
    raise SystemExit("Expected five columns: search, clicks, impressions, CTR and position.")
if table[1][0].startswith("http"):
    raise SystemExit("This is the list of pages. Use the list of searches (Queries.csv).")
rows = []
for r in table[1:]:
    if len(r) >= 5 and r[0].strip():
        c, i = num(r[1]), num(r[2])
        rows.append({"search": r[0].strip(), "clicks": int(c), "impressions": int(i),
                     "ctr": c / i if i else 0, "position": num(r[4])})

names = [re.escape(n.strip()) for n in a.brand.split("|") if n.strip()]
brand = re.compile("|".join(names), re.I) if names else None
own = [r for r in rows if brand and brand.search(r["search"])]
rest = [r for r in rows if r not in own]
big = [r for r in rest if r["impressions"] >= a.min_impressions]

near = sorted((r for r in big if 4 < r["position"] <= 20), key=lambda r: -r["impressions"])
top = [r for r in big if r["position"] <= 4]
usual = median(r["ctr"] for r in top) if len(top) >= 5 else None
weak = sorted((r for r in top if usual and r["ctr"] < usual / 2), key=lambda r: -r["impressions"])

print(f"Searches in the export: {len(rows):,}   Your brand: {len(own):,}   With {a.min_impressions}+ impressions: {len(big):,}")
if len(rows) >= 1000:
    print("Note: Search Console exports stop at 1,000 searches, so smaller ones are missing.")
if not brand:
    print("WARNING: no --brand given, so searches for your own name are mixed in.")
print(f"\nClose to the top, position 4 to 20: {len(near)}")
for r in near[:10]:
    print(f"  {r['search'][:44]:<44} position {r['position']:>4.1f}   {r['impressions']:>6,} impressions   {r['clicks']:>4,} clicks")
if usual is None:
    print("\nToo few searches in the top 4 to judge which ones get unusually few clicks.")
else:
    print(f"\nIn the top 4 but under half your usual click rate ({usual:.1%}): {len(weak)}")
    for r in weak[:5]:
        print(f"  {r['search'][:44]:<44} position {r['position']:>4.1f}   {r['ctr']:.1%} click   {r['impressions']:>6,} impressions")
with open(a.out, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["group", "search", "position", "impressions", "clicks", "click_rate"])
    for g, rs in (("close to the top", near), ("top 4, few clicks", weak)):
        w.writerows([g, r["search"], r["position"], r["impressions"], r["clicks"], round(r["ctr"], 4)] for r in rs)
print(f"\nSaved {len(near) + len(weak)} searches to {a.out}")
