#!/usr/bin/env python3
"""Read a sample of a store's public pages and list the SEO problems worth fixing."""
import argparse
import csv
import gzip
import json
import re
import time
import urllib.error
import urllib.request
import urllib.robotparser
from collections import Counter, defaultdict
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("store", help="for example https://example.com")
p.add_argument("--pages", type=int, default=40, help="most pages to read (default 40, limit 200)")
p.add_argument("--delay", type=float, default=1.5, help="seconds between pages")
p.add_argument("--wait", type=float, default=30, help="seconds to wait if the store asks to slow down")
p.add_argument("--out", default="seo-check.csv")
a = p.parse_args()
AGENT = "MarketingSkillsClub-SEO-Check/1.0"
start = a.store if "://" in a.store else "https://" + a.store


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read(5_000_000)
            if r.headers.get("Content-Encoding") == "gzip" or body[:2] == b"\x1f\x8b":
                body = gzip.decompress(body)
            return r.status, r.geturl(), body.decode("utf-8", "replace"), r.headers.get("X-Robots-Tag", "")
    except urllib.error.HTTPError as e:
        return e.code, url, "", ""
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, url, str(e), ""


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = self.desc = self.canonical = ""
        self.robots, self.h1, self.ld = "", 0, []
        self.imgs = self.no_alt = 0
        self._in, self._svg = None, 0

    def handle_starttag(self, tag, attrs):
        d = {k: v or "" for k, v in attrs}
        if tag == "svg":
            self._svg += 1
        elif tag == "title" and not self._svg and not self.title:
            self._in = "title"
        elif tag == "meta" and d.get("name", "").lower() == "description":
            self.desc = d.get("content", "").strip()
        elif tag == "meta" and d.get("name", "").lower() in ("robots", "googlebot"):
            self.robots += " " + d.get("content", "").lower()
        elif tag == "link" and "canonical" in d.get("rel", "").lower().split():
            self.canonical = d.get("href", "")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img":
            self.imgs += 1
            self.no_alt += "alt" not in d
        elif tag == "script" and "ld+json" in d.get("type", "").lower():
            self._in = "ld"
            self.ld.append("")

    def handle_endtag(self, tag):
        if tag == "svg":
            self._svg = max(0, self._svg - 1)
        if tag in ("title", "script"):
            self._in = None

    def handle_data(self, data):
        if self._in == "title":
            self.title += data
        elif self._in == "ld":
            self.ld[-1] += data


def products(blocks):
    """Product entries in the structured data, however deeply they are nested."""
    found, queue = [], []
    for b in blocks:
        try:
            queue.append(json.loads(b))
        except ValueError:
            continue
    while queue:
        x = queue.pop()
        if isinstance(x, list):
            queue += x
        elif isinstance(x, dict):
            t = x.get("@type", [])
            if {"Product", "ProductGroup"} & set([t] if isinstance(t, str) else t):
                found.append(x)
            queue += [v for v in x.values() if isinstance(v, (dict, list))]
    return found


status, home, html, _ = get(start)
if status != 200:
    raise SystemExit(f"Couldn't open {start} (answer: {status or html}).")
if urlsplit(home).path.rstrip("/") == "/password":
    raise SystemExit("This store is behind a password page, so Google can't read it either.")
root = "{0.scheme}://{0.netloc}".format(urlsplit(home))
host = urlsplit(home).netloc

rules = urllib.robotparser.RobotFileParser()
code, _, robots, _ = get(root + "/robots.txt")
rules.parse(robots.splitlines() if code == 200 else [])
if not rules.can_fetch(AGENT, home):
    raise SystemExit("The store's robots.txt asks tools like this not to read it. Stopping.")

listed, todo, seen_maps = [], [root + "/sitemap.xml"], set()
while todo and len(seen_maps) < 25:
    m = todo.pop(0)
    if m in seen_maps or urlsplit(m).netloc != host:
        continue
    seen_maps.add(m)
    code, _, xml, _ = get(m)
    locs = [u.replace("&amp;", "&").strip() for u in re.findall(r"<loc>\s*(?:<!\[CDATA\[)?([^<\]]+)", xml)]
    if "<sitemapindex" in xml:
        todo += locs
    else:
        listed += [u for u in locs if urlsplit(u).netloc == host]


def kind(url):
    path = urlsplit(url).path
    for k in ("products", "collections", "blogs", "pages"):
        if f"/{k}/" in path:
            return k
    return "other"


# Mostly products and collections, since those are the pages that sell.
by_kind = defaultdict(list)
for u in dict.fromkeys(listed):
    if u.rstrip("/") != home.rstrip("/"):
        by_kind[kind(u)].append(u)
room = max(1, min(a.pages, 200)) - 1
picked = [home]
for k, share in (("products", .5), ("collections", .25), ("blogs", .1), ("pages", .1), ("other", .05)):
    have = by_kind[k]
    n = min(len(have), max(1, round(room * share)))
    picked += [have[int(i * len(have) / n)] for i in range(n)] if have else []
picked = [u for u in dict.fromkeys(picked) if rules.can_fetch(AGENT, u)][: room + 1]

issues, pages, slowed = defaultdict(list), [], False
for i, url in enumerate(picked):
    if i:
        time.sleep(a.delay)
    code, final, html, header = (200, home, html, "") if i == 0 else get(url)
    if code in (429, 430) and not slowed:
        # The store asked for a slower pace. Wait, then read at a third of the speed.
        slowed = True
        a.delay *= 3
        time.sleep(a.wait)
        code, final, html, header = get(url)
    if code in (429, 430):
        print("The store asked us to slow down, so this covers only the pages read so far.")
        break
    pages.append(url)
    if code != 200:
        issues["broken"].append((url, f"answer {code or 'none'}"))
        continue
    if final.rstrip("/") != url.rstrip("/"):
        issues["moved"].append((url, "goes to " + final))
        continue
    g = Page()
    g.feed(html)
    title = " ".join(g.title.split())
    if "noindex" in g.robots or "noindex" in header.lower():
        issues["hidden"].append((url, "noindex"))
    if g.canonical and urljoin(url, g.canonical).split("#")[0].rstrip("/") != url.rstrip("/"):
        issues["canonical"].append((url, "points to " + urljoin(url, g.canonical)))
    if not title:
        issues["no_title"].append((url, ""))
    if not g.desc:
        issues["no_desc"].append((url, ""))
    if g.h1 == 0:
        issues["no_h1"].append((url, ""))
    if g.no_alt:
        issues["alt"].append((url, f"{g.no_alt} of {g.imgs} images"))
    if kind(url) == "products":
        ps = products(g.ld)
        if not ps:
            issues["no_product"].append((url, ""))
        elif not any(x.get("offers") or x.get("hasVariant") for x in ps):
            issues["no_price"].append((url, ""))
    pages[-1] = (url, title, g.desc)

read = [x for x in pages if isinstance(x, tuple)]
for key, idx in (("same_title", 1), ("same_desc", 2)):
    count = Counter(x[idx] for x in read if x[idx])
    issues[key] = [(x[0], x[idx][:70]) for x in read if count[x[idx]] > 1]

TEXT = [
    ("hidden", "Fix first", "Listed in the sitemap but told Google to stay away"),
    ("broken", "Fix first", "Listed in the sitemap but doesn't open"),
    ("canonical", "Fix first", "Tells Google a different page is the main one"),
    ("no_product", "Fix first", "Product page with no product data for Google"),
    ("no_price", "Fix first", "Product data has no price or stock"),
    ("no_title", "Fix first", "No page title"),
    ("same_title", "Worth doing", "Shares its title with another page"),
    ("moved", "Worth doing", "Sitemap lists an address that redirects"),
    ("no_desc", "Worth doing", "No description for search results"),
    ("same_desc", "Worth doing", "Shares its description with another page"),
    ("no_h1", "Later", "No main heading"),
    ("alt", "Later", "Images with no alt text setting"),
]
print(f"Store: {root}   Pages listed in the sitemap: {len(set(listed)):,}   Pages read: {len(pages)}")
if not listed:
    print("WARNING: no sitemap found at /sitemap.xml, so only the homepage was read.")
print("Read: " + ", ".join(f"{n} {k}" for k, n in Counter("homepage" if (x[0] if isinstance(x, tuple) else x) == home else kind(x[0] if isinstance(x, tuple) else x) for x in pages).items()))
level = ""
for key, lv, text in TEXT:
    hits = issues.get(key) or []
    if not hits:
        continue
    if lv != level:
        level = lv
        print(f"\n{lv}")
    print(f"  {text}: {len(hits)} of {len(pages)} pages")
    for u, why in hits[:2]:
        print(f"    {urlsplit(u).path or '/'}{'  (' + why + ')' if why else ''}")
if not any(issues.values()):
    print("\nNo problems found in the pages read.")
with open(a.out, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["priority", "problem", "page", "detail"])
    for key, lv, text in TEXT:
        w.writerows([lv, text, u, why] for u, why in issues.get(key) or [])
print(f"\nSaved every page and problem to {a.out}")
