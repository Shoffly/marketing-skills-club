#!/usr/bin/env python3
"""Count which stores AI assistants name, from answers saved in a CSV."""
import argparse
import csv
import re
from collections import Counter, defaultdict

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("answers_csv", help="columns: assistant, question, answer")
p.add_argument("--brand", required=True, help='your store, with other spellings: "Name|Other name|اسم"')
p.add_argument("--rivals", nargs="*", default=[], help="competitors, written the same way")
p.add_argument("--site", default="", help="your domain, for example example.com")
a = p.parse_args()

URL = re.compile(r"(?:https?://|www\.)[^\s)\]>\"'،]+", re.I)


def finder(names):
    parts = [re.escape(n.strip()) for n in names.split("|") if n.strip()]
    if not parts:
        raise SystemExit("A store name is empty.")
    # Arabic joins short words such as "and" or "from" to the next word.
    return re.compile(r"(?<!\w)[وفبلك]?(?:" + "|".join(parts) + r")(?!\w)", re.I)


def domain(url):
    return re.sub(r"^(?:https?://)?(?:www\.)?", "", url.lower()).split("/")[0].split("?")[0].rstrip(".,;:")


with open(a.answers_csv, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    missing = {"assistant", "question", "answer"} - set(reader.fieldnames or [])
    if missing:
        raise SystemExit("Missing columns: " + ", ".join(sorted(missing)))
    everything = list(reader)
rows = [r for r in everything if (r["answer"] or "").strip()]
if not rows:
    raise SystemExit("No answers to read.")

stores = {n.split("|")[0].strip(): finder(n) for n in [a.brand, *a.rivals]}
me = next(iter(stores))
named, first, by_ai, by_q, sites = Counter(), Counter(), defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0]), Counter()
for r in rows:
    text = URL.sub(" ", r["answer"])  # a name inside a link is not a mention
    hits = {s: m.start() for s, rx in stores.items() if (m := rx.search(text))}
    named.update(hits.keys())
    if hits:
        first[min(hits, key=hits.get)] += 1
    for group, key in ((by_ai, r["assistant"].strip()), (by_q, r["question"].strip())):
        group[key][0] += 1
        group[key][1] += me in hits
    sites.update({domain(u) for u in URL.findall(r["answer"])})

n = len(rows)
print(f"Answers read: {n}   Questions: {len(by_q)}   Assistants: {', '.join(by_ai)}")
if len(everything) > n:
    print(f"Left out, empty answers: {len(everything) - n}")
if n < 20:
    print("WARNING: under 20 answers. AI answers change each time, so treat this as a first look.")
print("\nWho gets named")
for s in sorted(stores, key=lambda s: (-named[s], s != me)):
    print(f"  {s[:28]:<28} {named[s]:>3} of {n} answers ({named[s] / n:.0%})   named first: {first[s]}{'   <- you' if s == me else ''}")
print("\nYou, by assistant")
for k, (t, h) in by_ai.items():
    print(f"  {k[:28]:<28} {h} of {t}")
gaps = [q for q, (t, h) in by_q.items() if not h]
print(f"\nQuestions where you were never named: {len(gaps)} of {len(by_q)}")
for q in gaps:
    print(f"  - {q}")
if sites:
    print("\nSites the answers linked to most")
    for s, c in sites.most_common(8):
        mine = a.site and (s == domain(a.site) or s.endswith("." + domain(a.site)))
        print(f"  {s[:40]:<40} {c} answer{'' if c == 1 else 's'}{'   <- your site' if mine else ''}")
else:
    print("\nNo links in these answers. Copy the sources too, or turn on web search.")
