# Airtable + Notion — Capability Adaptation Plan for 40 Modules

**Status:** Approved pre-development reference and **proposed implementation backlog**; not built, tested, or design-approved. Recorded 2026-12-20.
**Product:** Parallels & Meridians — Connected Work; agent-first operating layer for real businesses.
**Research sources:** https://www.airtable.com/ and https://www.notion.com/ plus primary vendor documentation linked below. Competitor descriptions reflect the reviewed 2026 product materials, not independent product acceptance testing.
**No new module:** Adapt into the 40 locked modules. Do not copy external code, logos, visuals, proprietary databases or user data.

## Executive decision

- **From Airtable:** relational business data, many saved views over one data source, visual interface builder, role-based interfaces, formulas/lookups, record-level AI enrichment, AI-assisted app/automation drafting, app templates, governance and MCP actions.
- **From Notion:** intuitive block-based rich documents, connected knowledge/wiki and verified pages, record pages containing linked context, databases with interchangeable views, contextual search/AI, embedded collaboration, reusable templates, agents triggered by schedules and events.
- **Our difference:** secure transactional business workflows, authoritative domain models and actual operational execution across inventory, CRM, HR, finance, procurement, dispatch, service and PnM Talent. **Do not** let tenant-defined no-code schemas circumvent business invariants or authorize arbitrary agent actions.

## A. Airtable-inspired capability backlog (14 features)

| ID | Priority | Capability | Primary module(s) | Product implementation |
|---|---|---|---|---|
| A01 | P0 | Reusable connected data-view engine | M01/M07 + domain modules | One authorized dataset, multiple grid/kanban/calendar/gallery/timeline views; save/filter/sort/group per user/team. |
| A02 | P0 | Relationship fields / record linking | M07/M03 + M14/M16/M18/M24 | Typed relationships and reverse views to canonical domain objects with tenant-aware referential rules. |
| A03 | P0 | Advanced grid editor and data density controls | M01/M07 | Keyboard-first spreadsheet-like browsing, inline validation, bulk edits, pin/resize/reorder columns, density modes. |
| A04 | P0 | Role-tailored interface/page composition | M01/M04/M07 | Tenant admin selects approved widgets, sources and layouts for employee/manager/executive roles; read/write separately permissioned. |
| A05 | P0 | No-code custom fields and reusable schemas | M07/M04 | Versioned tenant-specific field metadata, types, choice lists, validation, conditional visibility; no arbitrary SQL/schema mutation by end users. |
| A06 | P0 | Record-driven forms and approvals | M27/M07 | Context-prefilled, versioned forms and workflow mapping to permitted domain services; reuse existing form builder. |
| A07 | P1 | AI natural-language app/interface draft builder | M30/M07/M01 | Agent proposes a table/view/form/page/workflow configuration; user previews diff, validates access and explicitly publishes. |
| A08 | P1 | AI computed/enrichment fields | M30/M07/M29 | Configurable per-record AI extraction, classification, summarization, source links, field-level costs, schedule and review. |
| A09 | P1 | Formula, lookup and rollup builder | M07/M29 | Safe typed expression DSL, validated relation traversal and policy-filtered aggregates; deterministic formulas, no user code execution. |
| A10 | P1 | Templates and internal app catalogue | M07/M01/M32 | Reusable versioned industry-neutral workspace configurations; selective locked structure to preserve platform safety. |
| A11 | P1 | Visual interactive dashboard builder | M29/M07 | Trusted metric cards, charts, cross-filters, saved dashboards, drillthrough and per-role publication. |
| A12 | P1 | Agent access to view and configuration tools via MCP | M28/M30/M04 | Controlled, typed read/action/tool schema, delegated identity, approvals, audit, rate limits and tool quotas. |
| A13 | P2 | Large-scale external dataset federation / sync | M28/M29 | Connector-based synchronized/reference data, freshness markers and incremental sync; do **not** claim Airtable HyperDB scale. |
| A14 | P2 | AI-created bespoke analytics presentation canvases | M29/M30 | Optional governed generated reports/interactive cards, sourced from real metrics; no arbitrary executable UI code. |

**Prioritize A01–A06 during M01/M07/M27 foundations** where dependency-ready. A07–A12 only when stable record permissions, schema versioning and UI rendering exist.

### Airtable evidence / inspiration
- Platform: https://www.airtable.com/platform
- Interface Designer: https://www.airtable.com/platform/interface-designer
- Omni app building: https://www.airtable.com/platform/app-building
- Field Agents: https://www.airtable.com/platform/ai-agents
- Governance: https://www.airtable.com/platform/governance
- Canvas: https://www.airtable.com/platform/canvas
- MCP: https://www.airtable.com/platform/mcp
- December 2026 capabilities: https://www.airtable.com/articles/fall-release

## B. Notion-inspired capability backlog (14 features)

| ID | Priority | Capability | Primary module(s) | Product implementation |
|---|---|---|---|---|
| N01 | P0 | Block-based rich document editor | M07/M01 | Structured paragraphs, headings, lists, tables, files, embeds, task blocks and slash/command insertion; save/version safely. |
| N02 | P0 | Contextual record pages with rich content | M07 + M08/M09/M14/M16/M19 | 360° operational record with notes, tasks, files, relationships, linked views and activity; transactional fields remain governed. |
| N03 | P0 | Linked/embedded views with independent filters | M07/M01 | Embed permissioned views of canonical records into project/team/customer spaces without duplicating data. |
| N04 | P0 | Team knowledge hub and controlled wiki | M07/M30 | Searchable SOPs, playbooks, FAQs, templates, owners, tags and business-context links. |
| N05 | P0 | Knowledge verification and freshness | M07/M04 | Reviewed/verified pages, owner, verification expiry, version history, stale alerts; AI preferentially cites verified recent information. |
| N06 | P0 | Comments, mentions, tasks and activity | M07/M27 | Context-linked discussions, notifications, user assignments and audit within permission boundaries. |
| N07 | P1 | Multi-view projects/tasks | M16/M07 | One task object displayed in list, board, calendar, Gantt/timeline and dashboard; no duplicate project system. |
| N08 | P1 | Reusable page/document/task templates | M07/M16/M10 | Templates with validated fields, required approvals, versioning and tenant publication. |
| N09 | P1 | Slash command and command palette UX | M01/M07 | Fast insertion, switch view, attach, mention, create task, ask agent; keyboard and mobile alternatives. |
| N10 | P1 | Synced reusable content blocks | M07 | Centrally owned shared content with references, role-aware visibility, version propagation and opt-out/override controls. |
| N11 | P1 | Knowledge-grounded cross-module enterprise search | M07/M28/M30 | Search and cite authorized docs, records and optional connected sources with provenance and field-level permissions. |
| N12 | P1 | Contextual personal and custom knowledge agents | M30/M27 | Page/workspace-specific chat, trigger/schedule, allowed tools, permissioned knowledge and observable run history. |
| N13 | P2 | Guided publishing of selected internal/public knowledge | M32/M07/M26 | Permissioned publishing and embeds from approved content; review, SEO, localization, expiry, no accidental public child pages. |
| N14 | P2 | Calendar/mail integration as contextual work surfaces | M27/M28/M11 | Provider-backed agenda, tasks, notifications and email context; integrate rather than duplicate email providers. |

**Prioritize N01–N06 for shared M07 document/collaboration foundation**. N07–N12 extend existing M16/M30 capabilities rather than creating a separate Notion-like project product.

### Notion evidence / inspiration
- Platform: https://www.notion.com/product/notion
- Blocks and slash commands: https://www.notion.com/help/what-is-a-block and https://www.notion.com/help/keyboard-shortcuts
- Databases/views: https://www.notion.com/help/create-a-database and https://www.notion.com/help/views-filters-and-sorts
- Relations/rollups: https://www.notion.com/help/relations-and-rollups
- Wikis/verification: https://www.notion.com/help/wikis-and-verified-pages
- Synced blocks: https://www.notion.com/help/synced-blocks
- Database automations: https://www.notion.com/help/database-automations
- Custom Agents: https://www.notion.com/help/custom-agents
- Custom Agent permissions: https://www.notion.com/help/custom-agents-sharing-and-permissions
- Forms: https://www.notion.com/help/forms
- Publishing: https://www.notion.com/help/public-pages-and-web-publishing

## C. Consolidated module mapping

| Module | Adaptations / ownership |
|---|---|
| M01 Project Setup & Architecture | Original shared design system, advanced views/grid, page editor shell, app composer and slash/command UX; template primitives. |
| M02 Authentication & Identity | Strong shared identity for builders, knowledge editors, users, agent delegates. |
| M03 Multi-Tenancy & Organizations | Tenant scoping for custom fields/views, knowledge, connectors and documents. |
| M04 Roles, Permissions & Panels | Record/field visibility, configuration edit/publish, verified-page ownership, agent tool scope and approval policies. |
| M06 Subscription & Billing | Evolve/Elite/Enterprise/Eminence entitlements, AI credits, custom builder and search usage; separate PnM Talent billing. |
| **M07 Shared Platform Services** | **Canonical ownership of custom fields, view definitions, rich documents/wiki, linked records, task/comment/mention primitives, search and secure configuration APIs.** |
| M08–M13 People | Linked employee/candidate/shift/task views, onboarding templates, restricted HR knowledge, permissioned AI guidance. |
| M14–M18 Commercial | CRM record pages and views, sales/quote/project/supplier relationships, procurement and job-cost knowledge/templates. |
| M19–M25 Operations | Field job/asset/maintenance/stock linked context, checklists, operational SOPs, timeline and map-specific views. |
| M26 Customer Portal | Customer-permissioned record pages, documents, templates and accessible view projections. |
| **M27 Communications & Automation** | **Reuses existing forms/email/sequence/visual workflow engines; new triggers from views, wiki and records—not a second automation system.** |
| M28 API & Integrations | Connector catalog, data sync, optional Airtable/Notion import/export, safe MCP tools; permissions and audit. |
| M29 Reporting & Analytics | Formulas, lookups, rollups, dashboard composer, metric definitions, AI results evaluation. |
| M30 AI Assistance | AI interface drafting, per-record field agents, knowledge-grounded agents, proposal/review/publish states. |
| M31 Planning & Optimization | Constraint inputs sourced from authorized structured records; publish proposed outcomes through domain services. |
| M32 Public Marketing Website | Publish approved pages/embeds with SEO and localization via existing website studio; no separate site engine. |
| M33–M35 Platform operations | Secure rollout, config migration, performance and release validation of shared builder/knowledge infrastructure. |
| M36–M40 PnM Talent | Profile/portfolio content, member groups, knowledge resources, event templates and membership-scoped collaboration without automatic CRM marketing consent. |

## D. What already exists in our *requirements* (avoid duplicating)

- [MASTER_SCREEN_SUBSCREEN_ARCHITECTURE.md](MASTER_SCREEN_SUBSCREEN_ARCHITECTURE.md): 40-module proposed screen hierarchy and 16 shared screen families.
- [MASTER_WIREFRAME_BLUEPRINT.md](MASTER_WIREFRAME_BLUEPRINT.md): dashboard-driven configuration, shared design system and subscription locks.
- [DYNAMIC_FORMS_EMAIL_AUTOMATION_TODO.md](DYNAMIC_FORMS_EMAIL_AUTOMATION_TODO.md): schema-based form builder and single M27 automation engine.
- [AGENT_FIRST_PRODUCT_ARCHITECTURE.md](AGENT_FIRST_PRODUCT_ARCHITECTURE.md): agents executing governed outcomes from canonical data.
- [AI_AGENT_CONTROL_PLANE_TODO.md](AI_AGENT_CONTROL_PLANE_TODO.md): tool permissions, audit and controls.
- [LEMLIST_UI_UX_INSPIRATION.md](LEMLIST_UI_UX_INSPIRATION.md): campaign/inbox UI inspiration.

These items are **planned**, not yet fully implemented. The new requirements sharpen the shared **data/knowledge/interface platform** underneath existing modules.

## E. Business and security boundaries

1. **Canonical transactional domains, flexible projections:** Inventory stock, ledger/payment data, HR sensitive fields, attendance and permissions retain tested authoritative business schema and validation. User-created fields/views/blocks extend display and intake; they cannot override referential integrity, approval policy, balance or tenant rules.
2. **Single source of truth:** A record displayed in CRM grid, a Notion-inspired project doc and an AI view points to the same canonical object. No competing write paths or unsynchronized copies.
3. **No arbitrary tenant code or SQL:** Formula expressions in sandboxed safe typed DSL; schema/automation drafts pass validation and human approvals before publication.
4. **Fine-grained governance:** Record/field/column permissions verified *server-side* on queries, search, exports, AI retrieval, bulk actions, embeds, share links and automation tasks.
5. **Agent-first but controllable:** Every generated app/view/automation is initially a draft; show changes, scope, cost and required approvals before agent execution.
6. **Knowledge safety:** Source links, authorship, version, verification freshness and appropriate PII redaction; treat retrieved and editable page text as untrusted input.
7. **Operations and reliability:** Database indexes and query budgets for dynamic views, revision history, backups, audit logs, loading/offline/error states, strong test coverage.
8. **Model/provider-neutral:** No required Airtable or Notion subscription; optional governed integrations only.
9. **International and mobile:** FR/EN/ES/IT/DE, accessible keyboard and touch, tablet/mobile-specific editing and offline field workflows as needed.
10. **Commercial:** Keep SaaS tier locks separate from RBAC and PnM Talent one-time membership; no unlimited external AI/connector consumption by default.

## F. Priority release plan (not automatic scope expansion of M01)

**Foundation F0 (M01/M07 design and service contracts):** View schema & grid, linked authorized records, role-aware interface composition, custom field configuration, rich document blocks, wiki ownership/verification, comments and embeds. Build one real demo journey with persistent data.

**Foundation F1 (M27/M29/M30 integration):** Reusable templates, rollups, AI-assisted safe config drafting, record AI field jobs, model-agnostic knowledge retrieval with citations, search and agent run supervision.

**Foundation F2 (optional enterprise maturity):** Large datasets, cross-connector federation, generated bespoke visual canvases, public knowledge publishing and sophisticated cross-app agents.

**Proposed first acceptance journey:** Manager configures an authorized project/customer view → adds validated custom field → links real customer and work order → embeds the view in team SOP → verifies SOP → agent answers a sourced question → requests approval → creates an authorized follow-up task. Verify no cross-tenant/unauthorized data is surfaced, and no duplicate canonical record is created.

## G. Status accounting

Research & mapping: **documented**. UI inspiration: see [AIRTABLE_NOTION_UI_UX_REFERENCE.md](AIRTABLE_NOTION_UI_UX_REFERENCE.md). Final visual designs/prototypes, implementation, tests, deployment and performance claims: **not completed by this document**.
