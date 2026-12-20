# Sales Engagement & Revenue Automation — lemlist-Inspired Development Backlog

**Status:** Approved product requirements for the existing 40 modules; **not implemented or deployed**.
**Product:** Parallels & Meridians — Connected Work, an agent-first operating layer for real businesses.
**Research inspiration:** https://www.lemlist.com/ (reviewed December 2026).
**Design principle:** Build original, configurable workflows, domain services and UX. Do not copy lemlist proprietary code, interface, data or branding. No 41st module.

## Product objective

Provide an integrated **Sales Engagement Studio** in M14 CRM & Sales Pipeline, using M27 Communications & Automation as the workflow engine, M28 for external channels/providers, M29 for measurement, and M30 for governed AI agents. Differentiate by connecting outreach to the full opportunity → quotation → inventory/fulfillment → invoice/customer relationship lifecycle.

## P0 — Native sales communication foundation (Release A)

1. [ ] **Visual multichannel campaign and sequence builder** — M27 (M14 workspace; M28 adapters). Versioned visual canvas for email, provider-supported messages, calls/tasks, branches, approvals and simulation.
2. [ ] **Automated email sequences** — M27. Triggered/scheduled steps, delays, timezone-aware send windows, branching, reply/meeting/opt-out stop conditions, retries and idempotency.
3. [ ] **Unified customer conversation inbox** — M14 + M27. Tenant-scoped threads, owners, assignments, shared status and follow-up tasks; preserve source/channel.
4. [ ] **Reply detection, classification and intelligent follow-ups** — M27 + M30. Deterministic reply ingestion and suppression; AI-suggested classification with confidence, evidence, escalation and human override.
5. [ ] **Centralized contact and company profiles with deduplication** — M14. Relationship history, identity matching, merge controls, change history and contact preferences.
6. [ ] **Audience segmentation, lead scoring and qualification** — M14 + M29. Explainable configurable rules, saved segments, ICP-compatible attributes, human-editable scores.
7. [ ] **Personalized email templates and dynamic variables** — M27. Visual editor shared with existing form/email builder; safe rendering, preview/test, locale, missing-variable fallback.
8. [ ] **Deliverability monitoring, sending limits and unsubscribe management** — M07 + M27 (M28 provider). Domain/sender authentication health, bounces, complaint/opt-out suppression, sending quotas, audit and rate limiting.

**Release A acceptance:** Form submission/authorized import creates or updates lead → deduplication/segmentation → human-approved sequence → provider sends → replies/meetings/opt-outs automatically alter sequence → qualified opportunity and auditable CRM activity. Verify provider failures, replay, suppression, permissions and cross-tenant access denial.

## P1 — AI prospecting and multichannel intelligence (Release B)

9. [ ] **Buying-intent signals and configurable monitoring** — M14 + M30. Customer-permitted business and first-party triggers, provenance, source freshness and opt-in event subscriptions.
10. [ ] **AI prospect research and enrichment columns** — M14 + M30. User-defined research fields, source-grounded outputs, confidence and stale-data controls; no unsupported inferred personal attributes.
11. [ ] **Waterfall email/phone enrichment** — M28. Licensed providers, ordered fallback, accuracy/provenance, credits, data-rights controls and caching.
12. [ ] **ICP targeting and account-based campaigns** — M14. Configurable ICP segments, account hierarchies, buying committees, coordinated outreach and contact policies.
13. [ ] **AI-generated campaigns from natural-language instructions** — M27 + M30. Draft steps/content, simulate, validate policy and gain human approval before activation.
14. [ ] **Context-grounded AI message personalization** — M30 + M27. Use verified CRM/customer context and allowed signals; human-editable drafts, no fabricated details.
15. [ ] **Multichannel inbox for SMS/WhatsApp/calling** — M27 + M28. Official or authorized APIs, messaging templates and channel-specific permissions, rates and opt-outs.
16. [ ] **Sales call transcription, summaries and CRM updates** — M14 + M28 + M30. Provider integration, valid recording notice/consent, grounded summaries, reviewed CRM writes.
17. [ ] **Campaign experiments and revenue attribution** — M29. A/B assignments, cohort analytics, conversion funnel, attribution caveats and traceability to pipeline/revenue.
18. [ ] **Scheduling and meeting-booking automation** — M14 + M27 (M28 calendar). Availability, booking links, confirmations, no-show/reschedule flows and timezone awareness.

**Release B acceptance:** Approved signal → evidenced enrichment → agent-generated draft → user approval → policy-compliant multi-channel execution → meetings/replies logged and tracked → explainable performance reporting. Verify restricted channels, invalid provider credentials, credit exhaustion, opt-outs and AI errors.

## P2 — Specialized sales capabilities (Release C)

19. [ ] **Advanced calling/power dialer** — M27 + M28. Integrate reputable telephony first; country-specific restrictions, consent and manual fallback.
20. [ ] **Sales coaching and call intelligence** — M29 + M30. Source-backed summaries, coaching suggestions, permissioned call access and consent.
21. [ ] **Advanced mailbox and sender management** — M27 + M28. Per-sender reputation/limits, connected account health and organization policies; avoid synthetic warm-up networks.
22. [ ] **Personalized campaign landing pages, images and videos** — M27 + M32. Extend the dashboard-driven page/form builder with reusable personalization, safe publishing and tracking controls.
23. [ ] **Company/contact data marketplace** — M14 + M28. Access licensed vendors rather than build/scrape an unlicensed proprietary contact database; supplier contracts and provenance.
24. [ ] **External AI assistants operating our platform via MCP** — M28 + M30. Expose tenant-safe, permissioned tool contracts with scopes, confirmation for consequential writes, revocation and audit.
25. [ ] **AI-driven campaign optimization and autonomous outreach planning** — M29 + M30 + M31. Explainable proposals, experiments, budgets, human approval and rollback/pause capability.

**Release C acceptance:** Model-agnostic agents propose improvements from measured outcomes, obtain required approval and execute via checked domain services; prevent unattended policy-bypassing outreach or spend.

## Primary module ownership and dependencies

| Module | Responsibility |
|---|---|
| M02 Authentication & Identity | Connected identity, delegated auth and secure sessions |
| M03 Multi-Tenancy & Organizations | Tenant-isolated records, provider credentials and policies |
| M04 Roles, Permissions & Panels | Campaign author/publisher/sender permissions, agent action approvals |
| M05 Multilingual & International Settings | Localized templates, country-specific sending rules, time zones |
| M06 Subscription & Billing Engine | Plan entitlements, usage ceilings and provider-credit accounting |
| M07 Shared Platform Services | Messaging events, queuing, audit, notifications, suppression and telemetry |
| **M14 CRM & Sales Pipeline** | **Sales Engagement Studio** UI; contacts, companies, lead lifecycle, segmentation and ICP |
| M15 Quotes & Estimates | Transition qualified opportunities to authorized quotes |
| M17 Invoicing & Payments | Governed order-to-revenue outcomes and payment status links |
| M24 Inventory & Stock Management | Availability/context for authenticated downstream fulfillment |
| **M27 Communications & Automation** | **Primary builder and orchestration owner**: sequences, campaigns, templates, inbox and form-triggered workflows |
| **M28 API & Integrations** | Email/calendar/telephony/messaging/enrichment adapters and secure external MCP-compatible tools |
| **M29 Reporting & Analytics** | Deliverability, conversion, experiments, pipeline and agent ROI |
| **M30 AI Assistance** | Research, reply classification, personalization and agent governance |
| M31 Planning & Optimization Engine | Controlled campaign/resource optimization |
| M32 Public Marketing Website | Landing page and form-builder integration |
| M36–M40 PnM Talent | Reuse authorized communications infrastructure; membership does not imply marketing consent |

## Data/contract blueprint (to design and validate, not implemented)

Tenant-scoped canonical domain objects: Contact, Organization/Account, ProspectSignal, EnrichmentRequest, ConsentPreference, SuppressionEntry, SenderIdentity, ChannelConnection, Campaign, SequenceVersion, Enrollment, ScheduledStep, MessageAttempt, Conversation, ReplyEvent, Meeting, ExperimentAssignment, AgentExecution and Approval. Avoid duplicate authoritative contacts/threads across modules. Public/tenant events and tool actions must be versioned and permission-checked.

## Product and safety boundaries

- Core promise: **real business outcomes, not a generic AI email-writing app**. Every phase supports human-operated, AI-assisted and permissioned agent-executed workflows.
- No hardcoded tenant-specific form fields, industry workflows, campaigns, branding, pricing rules or model providers; tenant admins configure allowed behavior from dashboard.
- Follow applicable direct-marketing privacy/consent and legitimate-interest rules, regional electronic-marketing laws, preference and objection rights; distinguish transactional and marketing email.
- Enforce SPF/DKIM/DMARC guidance, compliant unsubscribes, abuse limits, sender reputation, bounce/complaint handling and suppression before send.
- Use only authorized APIs for LinkedIn or messaging; no unauthorized scraping, connection-bot campaigns or spam practices.
- Contact and phone enrichment requires data rights, lawful sourcing, provenance, accuracy controls and transparent usage charges.
- Agent actions require tenant isolation, RBAC, per-action scopes, approval checkpoints, tool allowlists, complete audits, budget limits, safe retries and manual fallback.
- Vendor adapters (Google/Microsoft mail/calendar, telephony/SMS/WhatsApp, enrichment, external lemlist where supported) are optional and replaceable. Do **not** make lemlist mandatory; no assumption of OEM/embedding rights.
- Preserve model-agnostic AI execution and the modular shared backend. No new module and no requirement to deploy 40 microservices.

## Proposed commercial entitlement ideas — NOT approved pricing

- **Evolve:** CRM, basic templates and simple follow-up workflows.
- **Elite:** Visual campaigns and unified inbox; limited AI personalization.
- **Enterprise:** Multichannel campaigns, enrichment/intent integrations and more agent allowances.
- **Eminence:** Governed autonomous revenue agents and predictive optimization.
- Feature unavailable states remain visible with accessible, subtle locked indicators in all clients. Email/telephony/data enrichment and AI usage must have transparent metering, quotas or credits; never promise unlimited paid third-party consumption.
- **PnM Talent:** separate membership and billing; no automatic sales outreach consent.

## Existing requirements to reuse (avoid duplicating implementations)

- docs/DYNAMIC_FORMS_EMAIL_AUTOMATION_TODO.md — reusable form builder, template editor, email delivery and workflow engine.
- docs/AI_WORKFORCE_REQUIREMENTS.md — approved sales/revenue agents and cross-module automation.
- docs/AGENT_FIRST_PRODUCT_ARCHITECTURE.md — agent identity, orchestration, human-agent governance.
- docs/AI_AGENT_CONTROL_PLANE_TODO.md — control plane, permissions, gateway, trace and policy.
- docs/MASTER_WIREFRAME_BLUEPRINT.md — enterprise UI, subscription locks and navigation.
- docs/DEVELOPMENT_EXECUTION_PROTOCOL.md — integrated implementation/testing delivery approach.

## Development instruction

When implementing M14, M27, M28, M29 or M30, Codex must read this backlog **alongside**, not instead of, the module specifications and existing requirements. Prioritize a verified Release A end-to-end sales journey before advanced enrichment/agents; distinguish planned, implemented, tested, committed and deployed capabilities in reporting.

## UI/UX design reference — approved
Read [LEMLIST_UI_UX_INSPIRATION.md](LEMLIST_UI_UX_INSPIRATION.md) before M14/M27/M29/M30 design and implementation. It documents reference patterns from lemlist for campaign canvases, guided launch, unified inbox, template library, actionable reporting and contextual AI, adapted into an original Parallels & Meridians cross-platform UX. Complete its prototype and acceptance checks rather than copying external screens.
