#!/usr/bin/env python3
"""Check a win-back email for broken promises, pressure and leftovers before it goes out."""
import argparse
import re

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("email_txt", help='a text file that starts with "Subject: ..."')
p.add_argument("--offer", default="", help='the offer the store approved, for example "10%%"')
a = p.parse_args()
with open(a.email_txt, encoding="utf-8-sig") as f:
    raw = f.read().strip()
m = re.match(r"subject:\s*(.*)\n", raw + "\n", re.I)
if not m:
    raise SystemExit('Start the file with "Subject: ..." on the first line.')
subject, body = m[1].strip(), raw[m.end():].strip()
text = subject + "\n" + body
fix, check = [], []

if not subject:
    fix.append("The subject is empty.")
elif len(subject) > 50:
    check.append(f"The subject is {len(subject)} characters. Phones often cut it off after about 40.")
if re.match(r"\s*(re|fwd?)\s*:", subject, re.I):
    fix.append("The subject pretends to be a reply or a forward.")
words = len(re.findall(r"\w+(?:['’]\w+)?", re.sub(r"https?://\S+", "", body)))
if words > 130:
    check.append(f"The body is {words} words. Aim for under 100.")
PRESSURE = r"last chance|final (?:notice|reminder)|act now|hurry|only \d+ left|expires? (?:today|tonight|soon)|don['’]t miss|آخر فرصة|الحق|أسرع"
GUILT = r"you forgot|you['’]ve abandoned|we['’]re (?:sad|hurt|heartbroken)|did we do something wrong|نسيتنا|زعلانين"
for pattern, why in ((PRESSURE, "sounds like pressure. Keep it only if it's true"), (GUILT, "makes the customer feel guilty")):
    for x in dict.fromkeys(w.lower() for w in re.findall(pattern, text, re.I)):
        (check if pattern is PRESSURE else fix).append(f'"{x}" {why}.')
offers = re.findall(r"\d+\s*%|\bfree (?:shipping|gift|delivery)|\bdiscount\b|خصم|شحن مجاني", text, re.I)
squash = lambda s: re.sub(r"\s", "", s.lower())
for o in dict.fromkeys(offers):
    if not a.offer:
        fix.append(f'"{o}" is an offer, but none was approved.')
    elif re.search(r"\d", o) and squash(o) not in squash(a.offer):
        fix.append(f'"{o}" doesn\'t match the approved offer, {a.offer}.')
links = re.findall(r"https?://[^\s)>\]]+", body)
main = [u for u in links if not re.search(r"unsub|preferences|optout|opt-out", u, re.I)]
if not main:
    fix.append("There's no link to come back with.")
elif len(set(main)) > 1:
    check.append(f"There are {len(set(main))} different links. One is clearer.")
if not re.search(r"unsubscribe|opt.?out|إلغاء الاشتراك|\{%?\s*unsub", body, re.I):
    fix.append("There's no way to unsubscribe. Add it, or confirm your sending tool adds it.")
for x in dict.fromkeys(re.findall(r"\[[^\]\n]{2,40}\](?!\()|\bTODO\b|lorem ipsum|example\.com", text, re.I)):
    check.append(f"Leftover to fill in: {x}")

print(f"Subject: {subject}  ({len(subject)} characters)\nBody: {words} words, {len(set(main))} main link{'' if len(set(main)) == 1 else 's'}")
print("\n" + ("FIX FIRST" if fix else "READY FOR A PERSON TO REVIEW"))
for x in fix:
    print("  Fix:   " + x)
for x in check:
    print("  Check: " + x)
raise SystemExit(1 if fix else 0)
