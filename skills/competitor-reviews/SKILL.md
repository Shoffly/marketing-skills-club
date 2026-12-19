---
name: competitor-reviews
description: Turn competitors' unhappy reviews into product page copy, ads and fixes, by counting what people complain about and checking the user's own store doesn't have the same problem. Use when someone asks for competitor review analysis, customer complaints, positioning or voice of customer research.
license: MIT
---

# Learn from competitors' bad reviews

Unhappy reviews tell you what shoppers worry about before they buy. If your store does that part well, say so.

## Tools, and how they work together
| Tool | What it does here | Needed? |
|---|---|---|
| Review pages | Google Maps, app stores, marketplaces, Reddit or the competitors' own product pages | Yes |
| OpenSEO | Collects Google reviews with `get_business_reviews`, and reads other review sites with `scrape_page` | Optional, uses credits |

## Steps
1. Ask for two to four competitors and where their customers leave reviews. Ask for the user's own reviews too.
2. Collect about 30 reviews of 3 stars or fewer for each store, newest first. Skip anything older than 18 months. Ask before spending credits.
3. Read 20 of them, then write a short list of themes, such as late delivery, wrong size, weak packaging, no reply, hard returns. Keep it under ten.
4. Make a CSV with the columns `store`, `rating`, `theme`. Give each review its main complaint.
5. Run `python3 scripts/review_themes.py reviews.csv --mine "Your store"`. It needs only Python 3.
6. For each complaint that's common for them and rare for the user, write one line for the product page and one ad idea. Back it with something real: a policy, a number, a photo, a happy review.
7. For complaints the user shares, suggest the fix first. Don't write copy about it yet.

## Rules
- Never say or hint that a named competitor is bad. Talk about what the user does well.
- Only claim what the store really does. "Free returns within 30 days" needs to be true.
- Don't quote a competitor's customer, and never include names.
- People who complain are not typical customers. Say "among unhappy reviews", not "among customers".
- Never suggest writing, buying or asking for fake reviews.
