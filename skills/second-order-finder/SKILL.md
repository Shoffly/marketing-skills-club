---
name: second-order-finder
description: Find when first-time buyers come back for a second order, which first products bring them back, and who to message now, using a Shopify orders export. Use when someone asks about repeat purchase rate, second orders, post-purchase timing, or one-time buyers.
license: MIT
---

# Second order finder

Shows when a store's first-time buyers really come back, so the follow-up goes out at that time and not on a guessed day 30.

## What you need
A Shopify orders export as CSV, 12 months or more: Orders, then Export, then Orders by date.

## Steps
1. Run `python3 scripts/second_order.py orders.csv`. It needs only Python 3. For slow-moving products such as furniture, add `--window 180`.
2. Give the share who came back, then the timing: when a quarter, half and three quarters of them had returned.
3. Compare first products. Name the ones clearly above and below the store's average, with the number of buyers.
4. Turn the timing into a test: the first message at the one-quarter day, a follow-up at the three-quarter day.
5. Write the first message around what they bought: how to use it, what goes with it, or when it runs out.

If you can't run the script, do it by hand: merge rows with the same order `Name`; drop cancelled, unpaid and fully refunded orders; keep only customers whose first order is at least 90 days old; count how many ordered again on a later day within 90 days.

## Rules
- A product with a high return rate may attract loyal buyers, not create them. Suggest a test, not a conclusion.
- A customer's first order in the file may not be their first ever. If the export doesn't reach back to the store's opening, say so.
- The suggested days show when people already return. They don't prove a message on that day adds sales. Keep a random group without the message to find out.
- The output CSV holds customer emails. Keep it on the user's computer, and only message people marked `accepts_marketing: yes`. WhatsApp and SMS need their own permission.
- Don't send anything. Hand over the list and the draft.
