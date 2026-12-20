# Dynamic Form Builder & Email Automation — Development To-Do

Status: Approved requirement for existing 40-module scope; not implemented.
Primary owner: M27 Communications & Automation.
Shared platform: M07 Shared Platform Services.
Additional integration: M04, M05, M06, M09, M14, M26, M28, M29, M30, M32, M36–M40 as relevant.

## P0 — Working foundation
- [ ] Dashboard-configurable, reusable form schema, field types, drag-and-drop layout, validation, conditional visibility, multi-step forms, accessible responsive rendering and versioning.
- [ ] Public and authenticated form publishing, secure embeddable forms, QR links, file uploads, spam protection, rate limiting, consent and tenant isolation.
- [ ] Submission inbox with permissions, statuses, assignment, attachments, search, export, audit trail and configurable mapping into domain records (e.g. CRM leads, ATS candidates, service requests).
- [ ] Branded email template builder with dynamic variables, preview, test sends, localization, reusable blocks and safe HTML rendering.
- [ ] Transactional email delivery with configurable provider adapters, templates, queueing, retries, idempotency, bounce handling and delivery status.
- [ ] Visual workflow automation with event triggers, conditions, delays, branching, scheduled actions, approval checkpoints, error handling, replay and activity history.
- [ ] End-to-end acceptance: website form -> validated submission -> CRM lead -> rule/agent classification -> authorized personalized email -> timed follow-up -> human task, with failures and consent handled.

## P1 — Advanced automation
- [ ] Campaigns, sequences, audience segments, scheduling, suppression lists, unsubscribe/preference management and compliant marketing consent.
- [ ] Forms and email automation templates for recruitment, HR, suppliers, service requests, customer portals and PnM Talent.
- [ ] Analytics for submissions, conversion funnels, sends, bounces, clicks (where lawful/available), campaign outcomes and automation reliability.
- [ ] Multilingual templates, sender identity/domain configuration, SPF/DKIM/DMARC guidance, deliverability health and sending limits.
- [ ] Role-based builder permissions, draft/review/publish workflows, testing/simulation, change history and rollback.

## P2 — Agent-first enhancements
- [ ] Natural-language AI generation of form drafts, templates and workflow drafts with human preview, validation and approval before publishing.
- [ ] AI-assisted request categorization, content suggestions, next-best-action and agent-driven cross-module workflows using governed tool contracts.
- [ ] Experimentation and optimization of form conversion and email effectiveness, with measurable business outcomes.

## Architectural and product rules
- [ ] No hardcoded tenant-specific fields, templates, workflows, brands or industry assumptions; configure through dashboard, with tested core schemas/security enforcement.
- [ ] Reuse M07 infrastructure and M27 orchestration; do not create a 41st module.
- [ ] All sending and agent actions must respect M02/M04 identity and delegated permissions, M06 entitlements/usage quotas, M07 audit, M28 connector boundaries and M30 governance.
- [ ] Distinguish transactional vs marketing messages, enforce lawful consent/opt-outs, protect personal data and avoid unsolicited bulk email.
- [ ] Manual, AI-assisted and permissioned agent-executed modes with human supervision and fallback.
- [ ] Include accessibility, mobile performance, tenant isolation, abuse prevention, provider outage recovery and end-to-end regression tests.

## Sales Engagement Studio extension (approved)
For M27 campaign sequences, CRM-triggered forms, email templates, deliverability and inbox functionality, read **[LEMLIST_SALES_ENGAGEMENT_TODO.md](LEMLIST_SALES_ENGAGEMENT_TODO.md)** alongside this document. It specifies 25 sales engagement capabilities, staged P0/P1/P2, with primary M27 orchestration and M14 CRM workspace ownership. **Reuse these shared builders and services; do not build a parallel email/sequence engine.** Status: approved backlog, not implemented.

## UI inspiration cross-reference
Use [LEMLIST_UI_UX_INSPIRATION.md](LEMLIST_UI_UX_INSPIRATION.md) for the visual form/email/sequence builder, template picker, contextual inspector, preview, publish and campaign status interaction guidelines. Reuse shared M07/M27 components across tenants; do not copy lemlist UI assets or introduce a second workflow canvas implementation.
