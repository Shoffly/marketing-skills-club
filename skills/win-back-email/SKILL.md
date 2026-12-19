---
name: win-back-email
description: Write one honest win-back email to customers who stopped buying, based on what they bought and why they may have left, then check it for pressure, invented offers and missing links. Use when someone asks for a win-back, re-engagement, lapsed customer or "we miss you" email.
license: MIT
---

# Write an honest win-back email

One email, about the thing they used to buy, with an easy way back. No countdowns, no guilt.

## Tools, and how they work together
| Tool | What it does here | Needed? |
|---|---|---|
| Shopify | Shows what they last bought and when | Recommended |
| Nonito | Sends the email to the right group, and stops for people who buy again | Optional |

Start with `customers-about-to-leave` if the user doesn't know who to write to.

## Ask first
What the customers last bought, how long ago, what has really changed since (new stock, a fixed problem, faster delivery), the link, and whether the store has approved an offer. If the user already said, don't ask again.

## Steps
1. Choose one likely reason, using the table. If you can't tell, use "they got busy".
2. Write it in under 100 words. Open with what they bought, not with the store. Give one reason to return and one link.
3. Write two subject lines under 50 characters that say what's inside.
4. Save the email as text, starting with `Subject: `, and run `python3 scripts/check_email.py email.txt`. If an offer is approved, add `--offer "10%"`.
5. Fix every "Fix" line. Explain every "Check" line to the user.
6. Suggest keeping 10 to 20% of the group out of the send, so the store can see if the email worked.

| Likely reason | What to write |
|---|---|
| They ran out and got busy | A reminder of the product, with a reorder link |
| The product doesn't run out | What goes with it, or what's new since |
| Something went wrong | An apology and what you fixed. Never a discount alone |
| Price | An approved offer, said once and plainly |

## Rules
- Only use facts the store gave you. Don't invent news, reviews, stock levels or deadlines.
- Never add a discount nobody approved.
- Send one email. If they don't come back, stop.
- Only write to people who accept marketing, and always include a way to unsubscribe.
- Don't send it. Hand over the text.
