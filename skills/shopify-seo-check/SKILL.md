---
name: shopify-seo-check
description: Check a Shopify store's products and pages for the search problems worth fixing first, such as copied descriptions, repeated titles, missing images and hidden pages. Use when someone asks for a Shopify SEO audit, an e-commerce SEO check, or why their products don't show up on Google.
license: MIT
---

# Check your Shopify SEO

Most SEO reports list a hundred things. This one aims for three.

## Tools, and how they work together
| Tool | What it does here | Needed? |
|---|---|---|
| Shopify | Gives the products export, and is where you fix things | Yes |
| Google Search Console | Shows which pages already get searches, so you fix those first | Recommended |
| OpenSEO | Checks the live site and adds search volumes | Optional, uses credits |

## Steps
1. Ask for the products export: in Shopify, open Products, then Export, and choose all products as CSV.
2. Run `python3 scripts/check_products.py products.csv`. It needs only Python 3 and never touches the live store.
3. If the user has a Search Console export, put the affected products that already get impressions at the top.
4. Check a few live pages for what the export can't show, such as hidden pages and missing price data: `python3 scripts/check_store.py https://example.com --pages 10`. Shopify limits how fast tools can read a store, so this may stop early. If it does, use OpenSEO's `run_site_audit`, or check three pages with Google's Rich Results Test. Ask before spending credits.
5. Open one example of each problem and confirm it's real.
6. Give the user three fixes at most. For each, say which products, what to change and where in Shopify.
7. Write new titles and descriptions for the worst five products. Use only facts the store gives you.

## What the results mean
- **Same title:** often products that differ only by colour or size. Add the difference to the title.
- **Same description:** often the supplier's text. Other stores may be using it too.
- **Blank search title or description:** not a problem by itself. Shopify uses the product's own title and description.
- **Hidden pages:** may be deliberate. Ask first.

## Rules
- Only run the live check on a store the user owns or manages.
- Don't promise rankings. These fixes remove obstacles. They don't guarantee traffic.
- Don't change anything in the store, and don't import a file back. Hand over the list.
