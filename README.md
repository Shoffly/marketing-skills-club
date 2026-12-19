# Marketing Skills Club

Free marketing skills for Claude, ChatGPT and other AI agents. They help online stores bring back the customers they already have.

Website: [marketingskills.club](https://marketingskills.club)

## Skills

| Skill | What it does | You need |
|---|---|---|
| [Find customers about to leave](skills/customers-about-to-leave) | Compares each customer with their own buying rhythm, then lists who is late and what they last bought. | Shopify orders export, 12 months or more |
| [Find the right day for a second order](skills/second-order-finder) | Shows when first-time buyers really come back, and which first products bring them back. | Shopify orders export, 12 months or more |
| [Write a WhatsApp template](skills/whatsapp-template-writer) | Writes the message in English and Arabic, then checks it against Meta's format rules before you submit. | A WhatsApp Business account to submit it |
| [Find products people buy together](skills/bought-together) | Keeps only the pairs that sell together more than luck explains, so your bundles are based on real orders. | Shopify orders export, 12 months or more |
| [Does AI recommend your store?](skills/ai-recommendation-check) | Asks AI assistants what your shoppers ask, then counts who gets named and which sites they rely on. | Your shoppers' questions. The skill helps you write them |
| [Write an honest win-back email](skills/win-back-email) | Writes one short email about what they used to buy, then checks it for pressure, guilt and offers nobody approved. | What these customers last bought, and when |
| [Check your Shopify SEO](skills/shopify-seo-check) | Reads your product export and lists the search problems worth fixing first, such as copied descriptions and repeated titles. | Shopify products export |
| [Find searches you almost rank for](skills/searches-you-almost-rank-for) | Finds the searches where you're already close to the top of Google, then picks one page to improve. | Search Console export |
| [Break down a competitor's ads](skills/competitor-ads) | Compares the ads competitors keep running with their new ones, then finds an angle nobody is using. | Two to four competitors to study |
| [Learn from competitors' bad reviews](skills/competitor-reviews) | Counts what unhappy customers complain about, then finds the ones your store can honestly do better. | About 30 unhappy reviews for each competitor |
| [Time your abandoned cart message](skills/cart-message-timing) | Shows how quickly your own shoppers come back by themselves, so you know when a message is worth sending. | Abandoned checkouts and orders exports |

The scripts need Python 3 and nothing else. You don't need a Nonito account.

## Use a skill

**Claude Code:** copy the skill's folder into `~/.claude/skills`.

```bash
git clone https://github.com/Shoffly/marketing-skills-club
mkdir -p ~/.claude/skills
cp -R marketing-skills-club/skills/customers-about-to-leave ~/.claude/skills/
```

**Any other agent:** open the skill's `SKILL.md`, copy it and paste it into a chat.

Then give it your file and ask, for example:

> Use this skill on orders.csv. Who should I message this week?

## Good to know

- The example results come from invented shops, not real customers.
- The scripts run on your computer and don't send your files anywhere. One of them, `check_store.py`, reads the public pages of a store you name. If you give a file to an AI agent, that agent's own privacy terms apply.
- Only message people who agreed to hear from you.
- Passing the WhatsApp check is not approval. Meta reviews every template.

## Suggest a skill

Open an issue and describe the job you want done. Please don't attach real customer data.

---

Licensed under [MIT](LICENSE). Built by [Nonito](https://nonito.io). Product names belong to their owners, who don't endorse this project.
