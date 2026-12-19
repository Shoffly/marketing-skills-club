#!/usr/bin/env python3
"""Find search problems in a Shopify products export. Nothing is read from the live store."""
import argparse
import csv
import html
import re
from collections import Counter, defaultdict

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("products_csv")
p.add_argument("--out", default="product-seo.csv")
a = p.parse_args()
csv.field_size_limit(10_000_000)
# Shopify renamed its columns. Accept the current and the older names.
NAMES = {"handle": ("url handle", "handle"), "title": ("title",), "body": ("description", "body (html)"),
         "seo_title": ("seo title",), "seo_desc": ("seo description",), "image": ("product image url", "image src"),
         "alt": ("image alt text",), "status": ("status",), "live": ("published on online store", "published")}

with open(a.products_csv, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    have = {(c or "").strip().lower(): c for c in reader.fieldnames or []}
    col = {k: next((have[n] for n in ns if n in have), None) for k, ns in NAMES.items()}
    if not col["handle"] or not col["title"]:
        raise SystemExit("This doesn't look like a Shopify products export. It needs a handle and a title column.")
    items = {}
    for row in reader:
        get = lambda k: (row.get(col[k]) or "").strip() if col[k] else ""
        h = get("handle")
        if not h:
            continue
        x = items.setdefault(h, {"images": {}, **{k: "" for k in NAMES}})
        for k in NAMES:
            x[k] = x[k] or get(k)
        if get("image"):
            x["images"][get("image")] = x["images"].get(get("image")) or get("alt")

plain = lambda s: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())
live = {h: x for h, x in items.items() if x["status"].lower() in ("", "active") and x["live"].lower() in ("", "true")}
if not live:
    raise SystemExit("No active, published products in this file.")
for x in live.values():
    x["text"] = plain(x["body"])
    # Blank search fields are fine: Shopify then uses the product's own title and description.
    x["shown_title"], x["shown_desc"] = x["seo_title"] or x["title"], x["seo_desc"] or x["text"]

titles = Counter(x["shown_title"].lower() for x in live.values())
texts = Counter(x["text"].lower() for x in live.values() if x["text"])
found = defaultdict(list)
for h, x in live.items():
    if not x["shown_desc"]:
        found["empty"].append((h, ""))
    elif x["text"] and texts[x["text"].lower()] > 1:
        found["copied"].append((h, f"shared by {texts[x['text'].lower()]} products"))
    elif len(x["text"].split()) < 20:
        found["short"].append((h, f"{len(x['text'].split())} words"))
    if titles[x["shown_title"].lower()] > 1:
        found["same_title"].append((h, x["shown_title"][:60]))
    if not x["images"]:
        found["no_image"].append((h, ""))
    elif missing := sum(not v for v in x["images"].values()):
        found["alt"].append((h, f"{missing} of {len(x['images'])} images"))
    if len(x["shown_title"]) > 60:
        found["long_title"].append((h, f"{len(x['shown_title'])} characters"))

TEXT = [("empty", "Fix first", "No description at all"), ("same_title", "Fix first", "Same title in search as another product"),
        ("copied", "Fix first", "Same description as another product"), ("no_image", "Fix first", "No product image"),
        ("short", "Worth doing", "Description under 20 words"), ("alt", "Worth doing", "Images with no alt text"),
        ("long_title", "Later", "Title over 60 characters, so it may be cut off")]
print(f"Products in the file: {len(items):,}   Live in the store: {len(live):,}")
level = ""
for key, lv, text in TEXT:
    if hits := found[key]:
        if lv != level:
            level = lv
            print(f"\n{lv}")
        print(f"  {text}: {len(hits)}")
        for h, why in hits[:2]:
            print(f"    {h}{'  (' + why + ')' if why else ''}")
if not any(found.values()):
    print("\nNo problems found.")
with open(a.out, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["priority", "problem", "product", "detail"])
    for key, lv, text in TEXT:
        w.writerows([lv, text, h, why] for h, why in found[key])
print(f"\nSaved every product and problem to {a.out}")
