# Marketing Skills Club

Free marketing skills for Claude, ChatGPT and other AI agents. They help online stores bring back the customers they already have.

Website: [marketingskills.club](https://marketingskills.club)

## Skills

| Skill | What it does | You need |
|---|---|---|
| [Find customers about to leave](skills/customers-about-to-leave) | Compares each customer with their own buying rhythm, then lists who is late and what they last bought | Shopify orders export |
| [Find the right day for a second order](skills/second-order-finder) | Shows when first-time buyers come back, and which first products bring them back | Shopify orders export |
| [Write a WhatsApp template](skills/whatsapp-template-writer) | Writes the message in English and Arabic, then checks it against Meta's format rules | Nothing to start. A WhatsApp Business account to submit it |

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

- The example results come from an invented shop, not a real customer.
- The scripts run on your computer and send nothing anywhere. If you give a file to an AI agent, that agent's own privacy terms apply.
- Only message people who agreed to hear from you.
- Passing the WhatsApp check is not approval. Meta reviews every template.

## Suggest a skill

Open an issue and describe the job you want done. Please don't attach real customer data.

---

Licensed under [MIT](LICENSE). Built by [Nonito](https://nonito.io). Product names belong to their owners, who don't endorse this project.
