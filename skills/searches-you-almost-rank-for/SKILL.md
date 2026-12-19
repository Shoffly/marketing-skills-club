---
name: searches-you-almost-rank-for
description: Find the searches where a store is already close to the top of Google, and the ones that rank well but get few clicks, using a Search Console export. Use when someone asks for quick SEO wins, striking distance keywords, low click-through rate, or which page to improve next.
license: MIT
---

# Find searches you almost rank for

Moving from position 11 to 6 is usually easier than starting from nothing. This skill finds where the store is already close, then picks one page to improve.

## Tools, and how they work together
| Tool | What it does here | Needed? |
|---|---|---|
| Google Search Console | Shows the real searches, positions and clicks | Yes |
| Shopify | Where you improve the product, collection or blog page | Yes, or your own site |
| OpenSEO | Reads Search Console directly, and adds search volume and who ranks above you | Optional, uses credits |

## Steps
1. Get the data. In Search Console, open Performance, choose the last 3 months, then Export and Download CSV. If OpenSEO is connected, `get_search_console_performance` can read it without an export.
2. Run `python3 scripts/almost_ranking.py export.zip --brand "Store name|Other spelling"`. It needs only Python 3.
3. Drop searches the store shouldn't win: products it doesn't sell, places it doesn't deliver to, other companies' names.
4. For the best five, find the page. In Search Console, click the search, then open the Pages tab. The export doesn't link searches to pages, so don't guess.
5. Search Google for each one and look at the first five results. Are they product pages, collections or guides? If the store's page is a different type, that's probably the problem.
6. If OpenSEO is connected, use `get_keyword_metrics` for volume and `get_serp_results` for who ranks. Ask before spending credits.
7. Choose one page. Write the exact changes: title, opening lines, missing answers, and links from two related pages.
8. Note the date and check the same search again in four weeks.

For searches in the top 4 with few clicks, rewrite the title and description first. Check the results page too: ads, shopping results or an AI answer may be taking the clicks, and a new title won't change that.

## Rules
- Position is an average across places and devices. Treat 8.4 and 9.1 as the same.
- The click rate is compared with the store's own usual rate, not an industry figure.
- Don't promise a position or an amount of traffic.
- Don't repeat the search phrase to fill the page. Answer what the person wants to know.
