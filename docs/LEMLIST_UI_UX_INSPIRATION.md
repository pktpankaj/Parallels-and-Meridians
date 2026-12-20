# lemlist-Inspired UI/UX Reference — Sales Engagement & Revenue Automation

**Status:** Approved **design inspiration and acceptance direction**; no production UI or full visual prototype implemented.
**Product:** Parallels & Meridians — Connected Work (agent-first Business Operating System).
**Primary workspaces:** M14 CRM/Sales Engagement Studio; M27 Communications & Automation; M28 integrations; M29 analytics; M30 agents.
**Reviewed reference:** https://www.lemlist.com/ (December 2026), including official product pages and help articles.
**Related feature backlog:** [LEMLIST_SALES_ENGAGEMENT_TODO.md](LEMLIST_SALES_ENGAGEMENT_TODO.md).

## Reference patterns we want to reinterpret — not copy

1. **Sequence-first authoring:** A visual step canvas with discrete action nodes (email, human task, approved external channel, wait, condition, API event), contextual inspector and immediate previews. lemlist reference: https://help.lemlist.com/en/articles/4452686-create-a-lemlist-campaign
2. **Guided setup and safe launch:** Clear progressive stages—configure workflow, select/validate audience, review/simulate/approve, publish—with visible status and failure diagnostics. Treat this as a functional pattern, not a copied tab layout.
3. **Unified relationship inbox:** Search/filterable conversation queue; channel-attributed thread; contact/company context and next actions; owners, priority and SLA. Reference: https://www.lemlist.com/product/unified-inbox
4. **Quick, reusable templates:** Form/email/sequence template library with preview, purpose, requirements, version history and editable starting points.
5. **Evidence-driven reporting:** Conversion funnels, channel/campaign performance, comparison windows, sender health, exceptions and actionable next-best actions rather than decorative analytics. Reference: https://www.lemlist.com/product/campaign-reporting and https://help.lemlist.com/en/articles/8964490-read-your-results-in-reports-tabs-filters-and-metrics
6. **Contextual AI assistance:** Agent actions available in the active workspace, grounded in the selected lead, campaign or business record, with diff/preview, tool scopes, cost and approval state visible. Do not rely on a standalone chatbot as the main interaction.
7. **Fast, uncluttered work surfaces:** Clear visual hierarchy, compact yet accessible density, inline editing, contextual controls and low-friction task completion.

## Original Parallels & Meridians UI architecture

Use our own approved Parallels & Meridians design system: navy #17243A, lavender #7775D8, off-white #F8F9FC; refine semantic palette and contrast tokens in M01. Original typography, icons, geometry, animations, spacing, microinteractions, layout and illustrations. No copied lemlist HTML/CSS, screenshots, artwork, brand marks, proprietary UI assets or pixel-for-pixel reproductions.

### A. Sales Engagement Studio (M14)
- Global application shell remains consistent across all 40 modules; primary in-workspace areas: **Overview, Prospects, Signals, Campaigns, Inbox, Agents, Analytics**. This is a proposed IA; dashboard admins can configure permitted navigation.
- Header: breadcrumb/record context, search/command access, status and scoped primary actions; persistent organization and role context.
- Prospects: advanced virtualized grid with saved filters, segments, bulk actions, account context, enrichment provenance, consent state and agent-suggested next action. Contact preview as a contextual pane, not a navigation dead end.
- Campaigns: campaign table/board with lifecycle states draft, in review, scheduled, active, paused, complete/failed; visible reply/suppression health.

### B. Campaign & Automation Canvas (M27)
- On wide screens: left node/action palette or steps, center interactive workflow canvas, right contextual step editor/validation/preview; panels are resizable/collapsible and keyboard accessible.
- Node types: trigger, audience filter, send via authorized channel, wait/schedule, condition, task, approval, AI suggestion, integration action, outcome, stop.
- Interactions: drag/reorder, keyboard alternatives, auto-layout, zoom/minimap for long flows, inline validation, side-by-side simulation, version diff, undo/redo, draft autosave, explicit publish/rollback.
- Show side effects *before* publication: recipient count, channel permissions, sending limits, credits, consent exceptions, fallbacks and required approvals.
- Do not silently activate AI-generated workflows; generated content stays a reviewed draft until approved.

### C. Unified Communications Inbox (M14 + M27)
- Desktop: (1) filterable conversation list; (2) active chronological thread with channel and sender attribution; (3) context/AI panel with company, deal, recent transactions, consent, tasks and suggested actions.
- Fast in-thread actions: respond through a permitted connected sender, assign, label, snooze, create a task, update pipeline, stop campaign, schedule meeting, hand off to a human.
- Explicit distinguish generated draft vs human message vs sent/failed message; show original-channel attribution and provider status.
- Prevent duplicate responses with assignment, lock/coordination and concurrency-safe send state.

### D. Templates & Dynamic Form/Email Builder (M27 + M07)
- Searchable categories and purpose-based templates, preview of desktop/mobile rendering, accessibility and field-level validation.
- Email editor: brand tokens, dynamic variables, safe HTML rendering, preview per recipient/locale, test send and subject/body variants.
- Form builder: drag-and-drop fields, conditional logic, multiple steps, mapped CRM/ATS/service destinations, preview of data handling and publishing permissions.
- Reuse the same configuration, versioning and event infrastructure as the sales campaign builder; avoid duplicate workflow engines.

### E. Insights, Deliverability & Performance (M29)
- Start with a clear metric hierarchy: **attempted → delivered → replied → qualified → meeting → won**, explaining the population, time window and attribution limits of each metric.
- Saved view/filter bar; period comparisons; performance by channel/step/segment; operations anomalies; queue/consent health; drill down to source records.
- Dashboard configurable by authorized users; analytics must use real authorized data and distinguish estimates from observed events.

### F. Agent-First Control & Human Review (M30 + M07/M04)
- Contextual agent panel: **Goal → Proposed Plan → Requested Permissions/Costs → Approval → Execution → Evidence/Result**.
- Show acting agent identity, delegated user, allowed tools, tenant boundary, approval state, progress, exceptions and audit link.
- Provide pause/cancel and manual takeover. Consequential actions follow server-enforced approval rules; no hidden autonomous campaign launches.

### G. Cross-platform adaptations
- **Desktop:** productive multi-pane workspaces, resizable inspectors, keyboard command navigation and dense data grids.
- **Tablet:** two-pane adaptive layouts with collapsible context and clear primary action placement.
- **Mobile/PWA/iOS/Android:** task-first pages, single primary content pane, full-screen composer/canvas step editing, quick triage/reply/approval; avoid shrinking a desktop canvas into unreadable text.
- Preserve workflow version/status/approval semantics across devices, with accessible touch targets and robust draft conflict handling.

## Shared interaction and quality contract

- Original, premium, unmistakably Parallels & Meridians visual hierarchy; approachable clarity without generic SaaS template appearance.
- WCAG-oriented accessibility: keyboard paths for drag/drop alternatives, focus order, ARIA labels, readable contrast, reduced motion, error messaging, localized date/time/currency.
- States for every view: loading, empty, offline/unavailable, error, partial success, stale provider sync, permission denied, entitlement locked, pending approval.
- Subscription restrictions: subtle semi-transparent locks with accessible explanation and clear upgrade context; backend must enforce entitlement.
- Do not fake operational UI. Buttons and workflow steps must connect to real, tested behavior or be explicitly labeled concept/prototype.
- Performance: progressive loading, stable scrolling, responsive forms, efficient large lists, retryable background operations and visible send/progress feedback.
- Tenant-specific fields, templates, segmentation, channel settings and navigation remain admin-configurable through dashboards; invariant security is in tested code.

## Prototype deliverables and acceptance checks

- [ ] Design system tokens and original component library approved in M01 before finalizing M14/M27 visual implementation.
- [ ] High-fidelity desktop and mobile prototypes: Sales Engagement overview, Prospects grid, Campaign canvas, Unified inbox, Template picker/editor, Agent approval panel, Reporting view.
- [ ] Demo journey 1: inbound form → prospect profile → campaign draft → preview/consent check → approval → publish → reply → qualified CRM opportunity.
- [ ] Demo journey 2: prospect reply → stop pending messages → inbox triage → agent proposes next step → human approves → meeting/task recorded.
- [ ] Demo journey 3: admin changes plan/permissions/sending policy → UI responds coherently, forbidden server actions remain blocked.
- [ ] Verify keyboard, screen reader, mobile, localization, tenant isolation, provider errors, consent suppression, workflow rollback and agent audit continuity.
- [ ] Test with representative sales and operations users; capture completion time, errors, clarity and improvements before declaring UX complete.

## Reference links (for pattern study, not code/asset reuse)

- https://www.lemlist.com/
- https://help.lemlist.com/en/articles/4452686-create-a-lemlist-campaign
- https://www.lemlist.com/product/unified-inbox
- https://www.lemlist.com/product/campaign-reporting
- https://help.lemlist.com/en/articles/8964490-read-your-results-in-reports-tabs-filters-and-metrics

**Implementation note:** This is the UI inspiration contract for the lemlist-inspired feature roadmap. Codex/OpenCode/Claude Code should read it together with [MASTER_WIREFRAME_BLUEPRINT.md](MASTER_WIREFRAME_BLUEPRINT.md), [LEMLIST_SALES_ENGAGEMENT_TODO.md](LEMLIST_SALES_ENGAGEMENT_TODO.md), [DYNAMIC_FORMS_EMAIL_AUTOMATION_TODO.md](DYNAMIC_FORMS_EMAIL_AUTOMATION_TODO.md), and the root AGENTS.md. Reuse shared UX primitives across all 40 modules rather than duplicating lemlist-style components inside M14/M27.
