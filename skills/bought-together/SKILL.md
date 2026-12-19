---
name: bought-together
description: Find which products customers buy in the same order more often than chance explains, using a Shopify orders export, and turn them into bundles, product page suggestions and follow-up messages. Use when someone asks about market basket analysis, frequently bought together, bundles, cross-selling or what to recommend.
license: MIT
---

# Find products people buy together

Popular products end up in the same order by luck. This skill compares how often two products are bought together with how often luck alone would put them together, and keeps only the pairs that beat it.

## What you need
A Shopify orders export as CSV, 12 months or more: Orders, then Export, then Orders by date.

## Tools, and how they work together
| Tool | What it does here | Needed? |
|---|---|---|
| Shopify | Gives the orders file, and is where you show the pair on product pages | Yes |
| Nonito | Sends the follow-up that suggests the second product | Optional |

## Steps
1. Run `python3 scripts/bought_together.py orders.csv`. It needs only Python 3. Sizes and colours are merged into one product. To keep them apart, add `--keep-variants`.
2. Read every "Left out" and "WARNING" line and tell the user what they mean.
3. Ask whether any pair is already sold as a bundle or shown as a suggestion in the store. That pair may be popular because the store pushes it.
4. For each of the top three pairs, suggest one action from the table and say why it fits.
5. Suggest testing one pair first, with a clear number to watch: the share of orders that contain both.

| What you see | What to try |
|---|---|
| Most buyers of A also buy B | Offer B on A's product page |
| Some buyers of A also buy B, and B runs out | Mention B in the message after A's order |
| Both are often bought together at full price | Sell them as a set, without a discount first |

If you can't run the script, do it by hand: merge rows with the same order `Name`; drop cancelled, unpaid and fully refunded orders and free items; count orders with A, with B and with both; divide A times B by all orders to get what luck explains.

## Rules
- Direction matters. "80% of grinder orders include beans" doesn't mean 80% of bean orders include a grinder. Use the wording in the output.
- Bought together doesn't mean one causes the other. Suggest a test, not a promise of extra sales.
- Don't suggest a discount by default. These people already buy both.
- If no pair passes, say so. Don't lower the limits until something appears.
