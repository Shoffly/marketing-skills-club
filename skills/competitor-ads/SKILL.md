---
name: competitor-ads
description: Break down competitors' ads from Meta's public Ad Library into hooks, offers and formats, compare the ones they keep running with the new ones, and turn the gaps into ad ideas. Use when someone asks for competitor ad analysis, a Facebook or Instagram ad teardown, or new ad angles.
license: MIT
---

# Break down a competitor's ads

Brands rarely keep paying for an ad they dislike. So the ads that have run longest are worth studying first.

## Tools, and how they work together
| Tool | What it does here | Needed? |
|---|---|---|
| Meta Ad Library | Shows the ads each brand is running now, free and without an account | Yes |
| Meta Ads | Where you test your own version | Later |

## Steps
1. Ask for two to four competitors and the country. Include one brand the user admires in another category.
2. Open the [Ad Library](https://www.facebook.com/ads/library/), choose the country and all ads, and search each brand's page. With a browser tool, read what's on screen. Otherwise, ask the user to paste the ads in. Aim for 10 to 20 per brand.
3. Make a CSV with the columns `brand`, `started`, `format`, `hook`, `offer`. Use the start date shown on the ad, written as YYYY-MM-DD. Leave out ads with no date.
4. Label each ad. Use the same few labels throughout:
   - **hook**: problem, result, proof, price, new, how it works, question
   - **offer**: none, percent off, bundle, free shipping, gift, trial
5. Run `python3 scripts/ad_patterns.py ads.csv`. It needs only Python 3.
6. Report three things: what they all do, what only the long-running ads do, and what nobody does.
7. Write three ad ideas for the user's store. At least one should use the gap nobody fills. Use the store's own facts and proof.

## Rules
- Long-running doesn't prove an ad is profitable. Some brands just forget. Say "kept running", not "winning".
- For ordinary ads, the library shows what's active now in most countries, so you can't see what they stopped.
- It doesn't show ordinary advertisers' sales or results. Don't guess them.
- Learn the angle. Never copy their words, images or claims.
- Collect by hand or with the user's own browser. Don't run a scraper against Meta.
