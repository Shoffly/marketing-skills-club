---
name: cart-message-timing
description: Work out when to send an abandoned cart message, using how quickly a store's own shoppers come back by themselves, then write the message for WhatsApp, SMS or email. Use when someone asks about abandoned cart timing, checkout reminders or cart recovery.
license: MIT
---

# Time your abandoned cart message

Message too early and you reach people who were about to buy anyway. Too late and they've forgotten. This skill uses the store's own shoppers to choose what to test.

## Tools, and how they work together
| Tool | What it does here | Needed? |
|---|---|---|
| Shopify | Gives the abandoned checkouts and the orders | Yes |
| Nonito | Sends the message after the wait you choose, and stops if they buy | Optional |
| WhatsApp | Where many shoppers read it. Needs their permission and an approved template | Optional |

## Steps
1. Ask for two CSV files: abandoned checkouts, and orders that run at least a week past them. Shopify says you can export abandoned checkouts when you export orders. It deletes them after three months, so export now.
2. Ask whether a cart reminder is already running, and after how long. If it is, some of these returns were caused by it. Say so in the result.
3. Run `python3 scripts/cart_timing.py checkouts.csv orders.csv`. It needs only Python 3. Both files need the columns `Email` and `Created at`.
4. Explain the result: how many come back, and how quickly.
5. Suggest the test the script prints. Judge it on orders per person messaged, not on opens.
6. Write the message. Name the product, answer the most likely doubt (delivery time, returns, payment) and link to the checkout. For WhatsApp, use `whatsapp-template-writer`.

## Rules
- The suggested time is a starting point to test. It shows when people return, not what a message would change.
- Keep a small group without any message. It's the only way to know what the message adds.
- Don't start with a discount. People learn to leave carts to get one.
- One or two messages, then stop. Stop as soon as they buy.
- Only message people who agreed to it on that channel. An email address is not permission for WhatsApp.
- The files hold customer emails. Keep them on the user's computer and don't paste them into the chat.
