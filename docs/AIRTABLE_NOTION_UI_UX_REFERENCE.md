# Airtable + Notion — UI/UX Inspiration Contract

**Status:** Approved **design reference and implementation guidance**, NOT a final visual prototype or completed UI.
**Date:** 2026-12-20.
**Brand:** Parallels & Meridians — Connected Work; original finalized owner-selected logo must be sourced from verified provided assets. UI palette starting tokens: navy `#17243A`, lavender `#7775D8`, off-white `#F8F9FC`.
**Related features:** [AIRTABLE_NOTION_CAPABILITY_ADAPTATION.md](AIRTABLE_NOTION_CAPABILITY_ADAPTATION.md).

## 1. Design intentions

**Airtable-inspired:** high-density structured tables with exceptional inline editing; saved multiple views on canonical data; clearly separated visual app/page composition from underlying data model; drag/drop layout and role-aware controls; helpful but restrained AI-assisted interface generation.

**Notion-inspired:** calm writing-first pages, effortless contextual content and slash insert; pages that combine narrative context, comments, tasks and filtered linked views; approachable navigable sidebar with favorites/recents; flexible table/board/calendar/timeline visualization; verified and source-backed team knowledge.

**Original product:** Neither a spreadsheet app nor a note editor. Each module has a purpose-built operational workspace, agent-first tasks, safe domain transactions, clear status and premium polish. Never reproduce Airtable or Notion screens pixel-for-pixel or reuse their logos, imagery, proprietary assets, fonts or CSS.

## 2. Component-level specifications

| Shared UI primitive | Desktop interaction | Tablet/mobile adaptation | Prototype acceptance |
|---|---|---|---|
| Universal workspace shell | Collapsible role-filtered sidebar, global command, breadcrumb, recents and context panel | Compact rail / task-first bottom nav | Context remains stable on role/tenant switching |
| Advanced record grid | Resize/pin/hide columns, keyboard cell navigation, group, bulk edit, clear validation, persisted views | Dedicated record cards or horizontally scrollable grid with focused cell edit | 1k+ sample rows responsive in demo, keyboard accessible, no unauthorized field disclosure |
| View switcher | Table / list / board / calendar / timeline / chart as relevant; saved personal/shared views | Small segmented selector or view sheet | One underlying record updates all views; no duplicates |
| Record detail / connected page | Business metadata header, tabs, narrative rich content, linked datasets, comments and contextual actions | Fullscreen focused record, collapsible context | Deep links, back-navigation, rights and edits preserved |
| Page/block editor | Insert via slash/toolbar, drag/reorder block, inline menu, autosave, version timeline | Tap-to-add blocks, bottom toolbar, resilient draft editing | Keyboard, screen reader, mobile touch; safe rendered content |
| Linked record chip / relation picker | Search permissioned objects, previews, reverse links and rollup info | Searchable modal sheet | Never suggest unapproved tenant data |
| Interface composer | Approved widget palette, central responsive preview, right inspector, versions/publish controls | Review/limited edits; full functionality where feasible | Draft→simulate permissions→publish→revert |
| Form builder | Field palette, logical rules, data mapping, per-device preview | Task-friendly field editor | Validation, consent, authenticated/public security and workflow mapping |
| Knowledge/wiki | Tree/outline navigation, search, ownership, verification and freshness badge | Search-first library, digestible reading | Verified content includes owner, source/version and expiry |
| Comments/mentions | Thread beside record/doc; resolved state and tasks | Bottom sheet/inline thread | Correct notifications, scopes and accessible actions |
| AI context/agent panel | Goal, linked sources, proposed changes, policy, approvals, run results | Bottom sheet/card workflow; human takeover | AI never silently publishes configuration or sensitive actions |
| Multi-purpose dashboard | Configurable trusted widgets/charts/views, cross-filters, drill-through | Stacked prioritized cards | Every metric traces to permitted data and definition |

## 3. Screen and subscreen additions to canonical architecture

These extend existing M01/M07 screens and modules; **do not create a new module**.

- **M01**: Component Library → Data Grid Lab, View Switcher Lab, Block Editor Lab, Responsive Interface Composer Lab, Agent Interaction States.
- **M04**: Role Editor → Field/record/view permission simulator, Builder publishing permissions, Verified Knowledge ownership.
- **M07**: Shared Services → **Workspace & Data Views** (view list, designer, saved/published versions); **Knowledge Hub** (wiki tree, doc editor, verified pages, templates); **Collaboration Inbox** (comments, mentions, tasks); **Search Center** (records/docs and grounded AI citations).
- **M14**: CRM → Prospect views, company 360° contextual notes, related campaigns/quotes in linked panels; avoid building a second contact system.
- **M16**: Projects → Project Workspace rich page, linked boards/calendar/Gantt, meeting notes, SOP references, tasks and attachments.
- **M27**: Visual Automation Studio → triggers from linked records and verified pages, reusable forms and communication templates; reuse existing builder.
- **M29**: Reporting → Dashboard Composer, Formula/Lookup/Rollup Inspector, metric lineage and definitions.
- **M30**: Agent Workspace → AI Configuration Draft Review, Evidence-linked Knowledge Answer, Field Agent Run Monitor, permission/approval view.
- **M32**: Website Studio → Publish selected approved pages and embed authorized forms/views without publicly exposing tenant data.
- **M36–M40**: PnM Talent → profile/portfolio content, member knowledge, event templates and permissioned collaboration.

## 4. Recommended representative high-fidelity screen set

**D01** — Unified enterprise shell: brand, multi-org role navigation, global actions, personalized dashboard, agent execution drawer.
**D02** — Record Data Workspace: dense table with grouping, filters, linked records, view switch, inline edits and right context.
**D03** — Page + Business Context: Notion-like block composition, but with purpose-built status, linked operational records and explicit action buttons.
**D04** — Workspace/Interface Builder: three-pane palette / canvas / property inspector, responsive previews, schema diff and publish controls.
**D05** — Verified Knowledge Hub: wiki tree, rich page, owner/verification/expiry, suggested linked records, cited agent Q&A.
**D06** — Multi-view Project Workspace: header, tasks Kanban/grid/timeline, notes/documents, capacity and source-linked AI summary.
**D07** — Agent-built Configuration Review: plain-language request → generated data/view/workflow draft → risk/permissions review → approve/publish.
**D08** — Responsive mobile field record: task-focused form, attachments and sync indicator with safely linked master records.

These eight designs supplement (do not replace) the representative M01/M14/M27/operations prototypes planned in the master architecture.

## 5. Original visual design rules

- Calm but high-information surfaces: generous hierarchy, not excessive whitespace; dense operational rows as a deliberate mode, with clear typography and alignment.
- Soft surface contrast, restrained lavender accent, crisp typography and original geometry/icons; do not make a Notion clone with its exact iconography/page composition or an Airtable clone with its visual grammar.
- Use contextual affordances for extra actions; visibly separate **View**, **Edit**, **Configure**, **Approve** and **Publish** permissions.
- Deeply related objects open in inspector/peek, with full-page escape and stable back-navigation. Preserve role, search, filter and draft state.
- Maintain global consistency across 40 modules, but allow specialized dispatch/maps, financial reconciliation, advanced forms and mobile technician tasks.
- Accessible focus, keyboard edits, reduced motion, readable contrast and responsive touch targets. Five languages FR/EN/ES/IT/DE; permission/entitlement status is localized and unmistakable.
- For Evolve/Elite/Enterprise/Eminence, feature-locked states remain discoverable with accessible subtle lock indicators and proper server enforcement.
- Separate SaaS subscription and PnM Talent membership; member-only content is not shared with an unrelated tenant.
- Consistent empty/loading/error/permission-denied/trial/overlimit/offline/partial-sync/approval-pending states with real actions rather than decorative placeholders.

## 6. AI-first interaction example

**Scenario:** a manager asks, “Create a procurement review space for warehouse shortages.”
1. Agent reads only authorized inventory, supplier and purchasing metadata.
2. It drafts a workspace with stock grid, suppliers relation, knowledge page, summary, review steps and a replenishment rule.
3. Designer shows schema changes, cost, missing fields, rules, permissions and linked canonical records.
4. Human admin reviews/publishes; server checks role/tenant/entitlements and applies safe configuration.
5. The workspace runs on actual inventory/purchasing APIs; no fake data, untracked state or duplicated stock ledger.
6. Supplier quote/PO/payment-related actions follow separate domain validation and approval gates.

## 7. Inspiration source references

- Airtable product / interface design: https://www.airtable.com/platform and https://www.airtable.com/platform/interface-designer
- Airtable AI builder: https://www.airtable.com/platform/app-building
- Airtable Canvas: https://www.airtable.com/platform/canvas
- Airtable governance: https://www.airtable.com/platform/governance
- Notion databases and views: https://www.notion.com/help/views-filters-and-sorts
- Notion content blocks and slash: https://www.notion.com/help/what-is-a-block and https://www.notion.com/help/keyboard-shortcuts
- Notion wikis/verified pages: https://www.notion.com/help/wikis-and-verified-pages
- Notion connected AI agents: https://www.notion.com/help/custom-agents

## 8. Required design handoff and acceptance

- [ ] Low-fidelity flows and navigation for D01–D08, with screenshots and annotated relationships.
- [ ] True high-fidelity original screens for desktop, tablet and mobile; component library/tokens; light/dark where applicable.
- [ ] Interactive prototypes connecting list/detail/linked view, page editor, builder, AI-generated draft, approval and rollback.
- [ ] Prototype states for privacy/permissions/locks/sync, invalid field/form, duplicate and external API failure.
- [ ] Validate via keyboard, screen reader, mobile/touch, multilingual overflow, realistic large datasets and real user walkthrough.
- [ ] Approve visuals before declaring **design complete**. OpenCode implements, Codex reviews, CI/browser tests verify real functionality. Screen inventory alone does not satisfy this gate.

**Status:** Design direction specified only; high-fidelity designs and interactive prototypes are not yet made or approved.
