---
name: ai-recommendation-check
description: Check whether ChatGPT, Claude, Gemini and other AI assistants recommend an online store when shoppers ask for what it sells, who they name instead, and which sites they rely on. Use when someone asks about AI visibility, AEO, GEO, "does ChatGPT recommend my store", or how to show up in AI answers.
license: MIT
---

# Does AI recommend your store?

Shoppers ask AI assistants what to buy. This skill asks the same questions, counts who gets named, and finds the few changes worth making.

## Ask first
What the store sells, who buys it, which countries it ships to, the store's name and its other spellings (Arabic too), its domain, and two to four competitors. If the user already said, don't ask again.

## Tools, and how they work together
| Tool | What it does here | Needed? |
|---|---|---|
| ChatGPT, Gemini or Claude | Answer the shopper questions | At least two |
| OpenSEO | Asks the same questions on a schedule with its AI visibility tracker, and keeps the history | Optional, uses credits |

## Steps
1. Write 5 to 10 questions a real shopper would ask, in the languages customers use. Never put the store's name in them. Mix "best", "where can I buy", "gift for" and problem questions. Show them to the user before going on.
2. Collect answers. Ask each question in a **new chat** with web search on, in at least two assistants, twice each. Use a private or logged-out window if possible, because memory of the store changes the answer.
3. Save them as a CSV with the columns `assistant`, `question`, `answer`. Keep the links from each answer.
4. Run `python3 scripts/score_answers.py answers.csv --brand "Name|اسم" --rivals "Rival One" "Rival Two" --site example.com`. It needs only Python 3.
5. Read the answers where the store is named. Check the assistant recommends it, describes it correctly, and isn't warning people off.
6. Open the sites the answers link to most. Note which ones could list this store: guides, reviews, marketplaces, forums.
7. Give the user at most three actions, each tied to a question they lost and a source you saw.

You can't do step 2 by answering the questions yourself in this chat. You already know the store's name, so the answers won't be fair. Use separate agents with no shared context, or ask the user to paste them in.

## Good actions
- Get listed on a page the answers already use.
- Write a page that answers the lost question directly, with prices, sizes, delivery areas and dates.
- Fix facts the assistants got wrong, first on the store's own site.

## Rules
- AI answers change each time. Report counts such as "4 of 20 answers", not a rank or a score.
- Being named isn't the same as being recommended. Read before you report.
- Don't promise a result. Nobody outside these companies controls what they answer.
- Never suggest fake reviews, paid posts presented as independent, or hidden text.
- Run it again with the same questions in a month. Comparing different questions tells you nothing.
