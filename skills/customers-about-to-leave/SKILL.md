---
name: customers-about-to-leave
description: Find repeat customers who are late against their own buying rhythm, using a Shopify orders export. Use when someone asks who is about to churn, who stopped buying, who to win back, or who to message this week.
license: MIT
---

# Customers about to leave

Someone who buys coffee every 20 days is late on day 35. Someone who buys shoes twice a year isn't. This skill compares each customer with their own rhythm, not one "90 days inactive" rule.

## What you need
A Shopify orders export as CSV: Orders, then Export, then Orders by date. Ask for at least 12 months. Larger exports arrive by email.

## Steps
1. Run `python3 scripts/find_lapsing.py orders.csv`. It needs only Python 3. The report date is the newest order in the file. For another date, add `--today YYYY-MM-DD`.
2. Read every "Left out" and "WARNING" line and tell the user what they mean for the result.
3. Report the groups below, the money behind each, and what the slipping group last bought.
4. Suggest one message for the slipping group, based on what they last bought. Start without a discount, since many may only need a reminder.
5. Suggest holding back a random 10 to 20% of the list. Comparing the two groups shows whether the message worked.

| Group | Time since last order | What to do |
|---|---|---|
| On time | Under 1.5 times their usual gap | Leave them alone |
| Slipping | 1.5 to 3 times | Message these first |
| Gone quiet | Over 3 times | One win-back attempt, then stop |

If you can't run the script, do the same steps by hand: merge rows with the same order `Name`; drop cancelled, unpaid and fully refunded orders; take the median gap in days between each customer's orders; divide days since their last order by that gap. If they have only one gap, average it with the store's median gap. Use 7 days as the smallest gap.

## Rules
- The output CSV holds customer emails. Keep it on the user's computer and don't paste it into the chat.
- Only message people marked `accepts_marketing: yes`. That column covers email. WhatsApp and SMS need their own permission.
- The 1.5 and 3 cut-offs are starting points, not proven numbers. Say so, and adjust to the store.
- Past spend is not revenue at risk. Don't present it as money that will be lost or recovered.
- One-time buyers are not covered. Use `second-order-finder` for them.
- Don't send anything. Hand over the list and the draft.
