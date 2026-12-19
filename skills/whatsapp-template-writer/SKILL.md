---
name: whatsapp-template-writer
description: Write WhatsApp Business message templates in English and Arabic and check them against Meta's format rules before submitting. Use when someone needs a WhatsApp template for carts, win-back, back in stock, order updates or offers, or asks why a template was rejected.
license: MIT
---

# WhatsApp template writer

Writes a template a customer would want to read, then checks the format before Meta does.

## Ask first
Who gets it and what they just did, the one thing they should do next, the language, and the link. If the user already said, don't ask again.

## Steps
1. Pick the category. An update about something the customer already did, such as an order, is UTILITY. Anything that invites them to buy, cart reminders included, is MARKETING.
2. Write it. Say why they're hearing from you in the first line, keep to one idea and one main button, and aim for under 300 characters.
3. For Arabic, write it fresh in the dialect the customers use. Don't translate the English line by line.
4. Save each language as JSON. Copy the shape of `examples/back_in_stock_en.json`.
5. Run `python3 scripts/check_template.py file.json`. Fix every "Fix" line. Explain every "Check" line.
6. Show the message as the customer will see it, with sample values filled in, next to the JSON.

## Format rules
- Name: lowercase letters, numbers and underscores.
- Body up to 1,024 characters. Text header and footer up to 60 each.
- Variables run `{{1}}`, `{{2}}` in order, each with a sample value. The body can't start or end with one.
- The header holds one variable. The footer holds none.
- Up to 10 buttons: at most 2 links, 1 phone and 1 copy code. Keep quick replies together.
- Button text up to 40 characters, with no emoji or variables. Under 25 is safer, since some tools use the older limit.

## Rules
- "Format OK" is not approval. Meta reviews every template and can change its category.
- Only for people who agreed to WhatsApp messages from this business. Give marketing messages a way to stop.
- Never invent a discount, deadline, stock level or review.
- Don't submit or send. Hand over the files.
