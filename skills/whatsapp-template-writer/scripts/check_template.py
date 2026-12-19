#!/usr/bin/env python3
"""Check a WhatsApp template JSON file against Meta's published format rules."""
import json
import re
import sys

VAR = re.compile(r"\{\{\s*([^{}]*?)\s*\}\}")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]")
PROMO = re.compile(r"(\d+\s*%|\bdiscount|\boffer|\bsale\b|\bfree\b|\bpromo|\bdeal\b|\bcoupon|خصم|عرض|مجان|تخفيض)", re.I)


def check(t):
    errors, warnings = [], []
    e, w = errors.append, warnings.append
    if not re.fullmatch(r"[a-z0-9_]{1,512}", t.get("name", "")):
        e("Name: use only lowercase letters, numbers and underscores, up to 512 characters.")
    if not t.get("language"):
        e("Language is missing, for example en or ar.")
    cat = str(t.get("category", "")).upper()
    if cat not in {"MARKETING", "UTILITY"}:
        e("Category must be MARKETING or UTILITY. This checker doesn't cover login codes.")
    parts = {}
    for c in t.get("components", []):
        kind = str(c.get("type", "")).upper()
        if kind in parts:
            e(f"There is more than one {kind}.")
        parts[kind] = c

    body = parts.get("BODY", {}).get("text", "")
    if not body.strip():
        e("Body is missing.")
    if len(body) > 1024:
        e(f"Body is {len(body)} characters. The limit is 1,024.")
    names = VAR.findall(body)
    if body.count("{{") != len(names) or body.count("}}") != len(names):
        e("Body has a broken variable. Write it as {{1}}.")
    if names:
        s = body.strip()
        if re.match(VAR, s):
            e("Body starts with a variable. Put words before it.")
        if re.search(VAR.pattern + r"[\s.!?,،؟]*$", s):
            e("Body ends with a variable. Put words after it.")
        if re.search(VAR.pattern + r"\s*" + VAR.pattern, s):
            w("Two variables sit side by side. Put words between them.")
        uniq = list(dict.fromkeys(names))
        if all(n.isdigit() for n in uniq):
            if [int(n) for n in uniq] != list(range(1, len(uniq) + 1)):
                e("Variables must run in order: {{1}}, {{2}}, {{3}}.")
            ex = parts["BODY"].get("example", {}).get("body_text", [[]])
            got = len(ex[0]) if ex and isinstance(ex[0], list) else 0
            if got != len(uniq):
                e(f"Body has {len(uniq)} variables but {got} sample values.")
        else:
            e("Use numbered variables like {{1}}. This checker doesn't cover named ones.")
        if len(VAR.sub("", body).split()) < 4 * len(uniq):
            w("Few words for this many variables. Meta can reject this.")

    h = parts.get("HEADER")
    if h and str(h.get("format", "")).upper() == "TEXT":
        ht = h.get("text", "")
        if len(ht) > 60:
            e(f"Header is {len(ht)} characters. The limit is 60.")
        if len(VAR.findall(ht)) > 1:
            e("Header can hold one variable.")
        if VAR.search(ht) and not h.get("example", {}).get("header_text"):
            e("Header has a variable but no sample value.")
    foot = parts.get("FOOTER", {}).get("text", "")
    if len(foot) > 60:
        e(f"Footer is {len(foot)} characters. The limit is 60.")
    if VAR.search(foot):
        e("Footer can't hold variables.")

    bs = parts.get("BUTTONS", {}).get("buttons", [])
    kinds = [str(b.get("type", "")).upper() for b in bs]
    for k, m in (("URL", 2), ("PHONE_NUMBER", 1), ("COPY_CODE", 1), ("QUICK_REPLY", 10)):
        if kinds.count(k) > m:
            e(f"Too many {k} buttons: {kinds.count(k)}. The limit is {m}.")
    if len(bs) > 10:
        e(f"{len(bs)} buttons. The limit is 10.")
    quick = [k == "QUICK_REPLY" for k in kinds]
    if sum(x != y for x, y in zip(quick, quick[1:])) > 1:
        e("Keep quick reply buttons together, before or after the others.")
    for b in bs:
        label = b.get("text", "")
        if len(label) > 40:
            e(f'Button "{label}" is {len(label)} characters. The limit is 40.')
        elif len(label) > 25:
            w(f'Button "{label}" is over 25 characters. Some sending tools still use that older limit.')
        if VAR.search(label) or EMOJI.search(label) or "\n" in label:
            e(f'Button "{label}" can\'t have variables, emoji or line breaks.')
        url = b.get("url", "")
        if len(url) > 2000:
            e("Button link is over 2,000 characters.")
        v = list(VAR.finditer(url))
        if v and (len(v) > 1 or v[0].end() != len(url)):
            e("A button link can hold one variable, at the very end.")
        if v and not b.get("example"):
            e("Button link has a variable but no sample value.")

    text = " ".join([body, foot, (h or {}).get("text", "")] + [b.get("text", "") for b in bs])
    if cat == "UTILITY" and PROMO.search(text):
        w(f'"{PROMO.search(text).group(0)}" sounds like marketing. Meta may move this to the marketing category.')
    if cat == "MARKETING" and not re.search(r"\bstop\b|unsubscribe|opt.?out|إيقاف|ايقاف|إلغاء", text, re.I):
        w("No way to opt out in the message. Add a quick reply such as Stop messages.")
    return errors, warnings


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: check_template.py template.json [more.json ...]")
    bad = False
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            t = json.load(f)
        errs, warns = check(t)
        bad |= bool(errs)
        print(f"{t.get('name', path)} ({t.get('language', '?')}): " + ("FIX FIRST" if errs else "FORMAT OK"))
        for x in errs:
            print("  Fix:  ", x)
        for x in warns:
            print("  Check:", x)
    sys.exit(1 if bad else 0)
