# PnM Growth Agent Pack

Ten custom **OpenCode subagents**, each with the `PnM-` prefix, adapted from the owner-provided Markdown roles. These are marketing/growth and product-communication agents, complementary to—not replacements for—development agents.

## Agent roster
- `PnM-chief-of-staff` — planning, routing, approvals and learning
- `PnM-technical-product-manager` — requirements and integration specifications
- `PnM-product-marketer` — positioning and product fact-checking
- `PnM-content-strategist` — long-form editorial strategy
- `PnM-brand-designer` — original visual and brand assets
- `PnM-organic-growth-manager` — SEO, AI-answer and organic social growth
- `PnM-lifecycle-marketer` — email and customer lifecycle programs
- `PnM-sales-development-rep` — account qualification and outreach drafts
- `PnM-customer-support-rep` — support drafts, handoffs and FAQs
- `PnM-data-analyst` — metrics, scorecards and learning reports

## Files and setup
- Agent definitions: `.opencode/agents/PnM-*.md` (ten files).
- Shared operating rules: `docs/agents/PnM-growth-team.md`.
- Project profile/memory: `docs/agents/PnM-team-memory.md`.
- Development contract: root `AGENTS.md`; read before implementation.

From your Mac local repository:
```bash
git pull
opencode
```
Then ask:
> Ask PnM-chief-of-staff to read the PnM growth rules and project memory, then coordinate a draft launch messaging plan across appropriate PnM agents. Do not send, publish, spend, or change live systems.

Agents have `mode: subagent` and initially deny shell and edit actions; they are for review and drafts until capabilities and scopes are deliberately configured. The parent OpenCode model can be used without hardcoding one provider in their YAML. The files do not themselves create cron jobs, grant app access, send mail or run background services.

The source of the pack was twelve owner-supplied Markdown files. The agents have been adapted for **Parallels & Meridians — Connected Work**, PnM Talent, the 40-module architecture, product claims and approval policies. The local downloadable ZIP prepared in ChatGPT preserves fuller wording from the uploaded original templates; GitHub definitions are concise project-tailored operational versions.
