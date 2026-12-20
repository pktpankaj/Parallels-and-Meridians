# Parallels & Meridians — Master Wireframe Blueprint
Status: Draft v0.1, awaiting visual prototype review and approval.
Brand descriptor: Connected Work
Product category: Business Operating System
Tagline: Your People. Your Work. One Platform.

## Design contract
Bespoke premium design; no generic AI templates or page-builder constraints. One backend and shared design system across desktop, responsive web/PWA, iOS/Android distribution and browser-based macOS/Windows. Mobile-specific interactions are allowed and expected. Tenant-specific content, workflows, fields, branding and dashboards configurable by authorized users; core application code and security rules remain tested and version-controlled.

## Global shell
- Desktop: persistent collapsible left navigation, global command/search, organization switcher, breadcrumb, contextual toolbar, main workspace, optional right context/AI panel, notifications and profile.
- Tablet: compact rail, adaptable split views, contextual drawers.
- Mobile: task-first home, bottom navigation for high-frequency actions, contextual full-screen flows, offline/sync status where required.
- Roles: platform super admin, tenant/company admin, employees, customers, partners, community members. Permission-aware menus and actions.
- Navigation groups: Home; People; Commercial; Operations; Customers & Integrations; Intelligence; Community; Settings. Website management and platform operations surfaced to authorized administrators.

## Core wireframe families
1. Executive overview: editable KPI widgets, saved views, alerts, tasks, trends, AI insight panel.
2. Record workspace: advanced table, column personalization, saved filters, bulk actions, side preview, audit trail.
3. Pipeline/board: configurable stages, drag/drop, quick edit, role-aware actions, automation.
4. Calendar/scheduling: day/week/resource views, capacity, availability, conflicts, reassignment.
5. Dispatch: map, timeline, unassigned jobs, technician lanes, optimization proposals and override.
6. Field/mobile task: guided checklist, camera/attachments, signature, GPS where appropriate, offline queue.
7. Financial workspace: quote/invoice lifecycle, approvals, reconciliation, tax/currency settings, reports.
8. Inventory/distribution: SKU catalogue, warehouse stock, batch/serial/expiry optional fields, replenishment, dealer orders, dispatch and proof of delivery.
9. Customer/partner portal: orders, requests, tickets, service status, documents, notifications.
10. AI and automation: contextual assistant, agent controls, triggers, workflow canvas, approval checkpoints and activity history.
11. Website studio: page tree, reusable blocks, responsive visual canvas, themes/tokens, localization, SEO, preview and publishing; no hardcoded tenant-specific pages.
12. Settings studio: branding, roles, custom fields, forms, workflows, integrations, subscriptions, international settings.

## Module-to-workspace coverage (all 40 locked modules)
| Module | Primary workspace |
|---|---|
| M01 Project Setup & Architecture | Design system, application shell, developer operations |
| M02 Authentication & Identity | Sign-in, MFA, profile and sessions |
| M03 Multi-Tenancy & Organizations | Organization switcher, company configuration |
| M04 Roles, Permissions & Panels | Role editor, access matrix, role-based panels |
| M05 Multilingual & International Settings | Locale, currency, translation configuration |
| M06 Subscription & Billing Engine | Plans, invoices, subscription management |
| M07 Shared Platform Services | Notifications, files, audit, global search |
| M08 HRMS Core People | Employee directory and profiles |
| M09 Recruitment & ATS | Hiring pipeline and candidate profiles |
| M10 Employee Lifecycle | Onboarding/offboarding workflows |
| M11 Workforce Scheduling | Shift calendar and capacity planner |
| M12 Attendance & Timesheets | Time capture, approval and timesheets |
| M13 Employee Mobile Portal | Mobile employee task hub |
| M14 CRM & Sales Pipeline | Accounts, leads and deal board |
| M15 Quotes & Estimates | Quote builder and approval |
| M16 Projects & Job Costing | Project workspace, budget and costing |
| M17 Invoicing & Payments | Invoice and payment workspace |
| M18 Purchasing & Suppliers | Purchase orders and supplier directory |
| M19 Field Service Management | Service jobs and work orders |
| M20 Planning & Dispatch | Dispatch board, map and timeline |
| M21 Technician Field Execution | Mobile job checklist and proof of service |
| M22 CMMS & Asset Management | Asset register and maintenance history |
| M23 Preventive Maintenance | Maintenance plans and calendar |
| M24 Inventory & Stock Management | Inventory, lots, transfers and replenishment |
| M25 Service Contracts & SLAs | Contracts, entitlements and SLA dashboard |
| M26 Customer Portal | Customer self-service workspace |
| M27 Communications & Automation | Messaging, templates and workflow automation |
| M28 API & Integrations | Integration catalogue and connection setup |
| M29 Reporting & Analytics | Report builder, KPI boards and drilldowns |
| M30 AI Assistance | Contextual AI copilot and agent console |
| M31 Planning & Optimization Engine | Scenario builder, optimization and comparison |
| M32 Public Marketing Website | Visual website studio and public pages |
| M33 VPS Deployment & Operations | Operations console and deployment status |
| M34 QA, Security & Performance | QA evidence and performance dashboards |
| M35 Production Launch & Onboarding | Onboarding wizard and rollout monitoring |
| M36 Community Membership | Membership signup and plans |
| M37 Professional Profiles & Directory | Profile editor and directory |
| M38 Communities & Messaging | Groups, discussions and messages |
| M39 Events, Learning & Mentoring | Events, sessions and learning hub |
| M40 Member Benefits & Administration | Benefits catalogue and community administration |

## Responsive behavior
Desktop: dense, multi-pane workspaces and keyboard shortcuts. Tablet: reduced panes and adaptive controls. Mobile: focused touch workflows, clear actions, camera/GPS where relevant, graceful offline behavior. Maintain feature parity for essential tasks without forcing identical layouts.

## Configuration architecture
Use reusable, versioned schemas for pages, widgets, custom fields, views, navigation, workflow definitions and branding. Tenant-scoped permissions and publication states. Visual editor with preview, undo, validation, audit history and rollback. No arbitrary executable code from tenant configuration.

## Design tokens (initial direction, subject to visual approval)
Navy #17243A, lavender #7775D8, off-white #F8F9FC. Accessible light/dark surfaces, typography scale, spacing system, motion guidelines, density modes and interaction states. Brand logo redesign pending approval.

## Prototype sequence and acceptance
P0: Global shell + executive dashboard (desktop/tablet/mobile).
P1: Advanced records grid + CRM pipeline.
P2: Dispatch workspace + technician mobile job.
P3: Website visual builder + tenant settings.
P4: Finance, inventory, AI, community and portals.
For each: realistic content, empty/loading/error states, keyboard and touch interactions, responsive review, permissions and localization, usability walkthrough and explicit approval before calling design final.

## Current status
Information architecture and wireframe specification drafted. Static conceptual dashboard sketch discussed in chat. No full interactive prototype, approved high-fidelity UI, or production implementation yet.


## Subscription-aware feature discovery and locks
- Plans (working names, pricing and entitlement mapping pending approval): Evolve, Elite, Enterprise, Eminence.
- Define one centrally managed entitlement catalogue keyed by stable feature IDs; include module, capability, allowed plans, optional usage limits, add-ons, trial/override rules, dependencies and localized upgrade descriptions.
- Platform admin can configure plans, plan-feature mapping, prices, limits, visibility, trial periods and add-ons through authorized dashboard controls. Never hardcode customer-facing plan availability into individual screens.
- All web, PWA and packaged mobile clients consume the same effective entitlement API and render consistent states: included, locked, trial, limit reached, temporarily unavailable.
- In navigation, module tiles, feature actions and configuration panels, show unavailable features as discoverable with a subtle translucent lock icon, restrained reduced emphasis and a required-plan label where useful. Do not confuse locked features with permission-denied features.
- Clicking an upsell-eligible locked item opens an accessible explanation: feature benefits, current plan, required plan, comparison, and upgrade action; preserve the user's context after upgrade.
- Hide or omit controls that expose sensitive or unauthorized resources; do not reveal data simply to upsell. Permission failures are separate from subscription entitlements.
- Enforce entitlements and limits server-side for APIs, background jobs, integrations and AI usage, not only in the interface. Define predictable behavior for downgrades, expired trials, over-limit states and grandfathered subscriptions.
- Ensure lock icons have text labels or accessible names, keyboard focus, sufficient contrast, and appropriate mobile touch targets; translucency must not make information unreadable.
- Billing lifecycle and upgrade flows integrate with M06, with plan administration via the super-admin dashboard and organization subscription management via tenant settings.
- Wireframe acceptance: change plan in preview; verify locked/unlocked states across desktop and mobile; confirm upgrade modal, backend denial, downgrade behavior, localization, and separate RBAC outcomes.

## PnM Talent naming update
- Customer-facing navigation: **PnM Talent** (replaces Community).
- PnM Talent includes M36 Membership, M37 Professional Profiles & Directory, M38 Communities & Messaging, M39 Events/Learning/Mentoring, and M40 Member Benefits & Administration.
- Maintain separate one-time membership entitlement and billing from the four BOS subscription plans, with optional purchase alongside a business subscription.
- Use PnM Talent in new wireframes, mobile navigation, member onboarding and pricing pages; legacy module identifiers remain M36–M40.

## Sales Engagement Studio — approved workspace extension
- M14 CRM surfaces an advanced **Sales Engagement Studio**: Prospects, Intent Signals, Campaign Builder, Unified Inbox, Revenue Agents and Performance views. M27 provides the reusable sequence/workflow and email builder; M28/M29/M30 provide integrations, analytics and governed AI.
- Include sequence canvas, prospect/contact workspace, conversation detail, agent action preview, sending permissions, opt-out visibility and campaign performance across desktop and mobile.
- Detailed scope and 25-capability priority mapping: **[LEMLIST_SALES_ENGAGEMENT_TODO.md](LEMLIST_SALES_ENGAGEMENT_TODO.md)**. These are design requirements, not implemented interfaces.

## lemlist UI/UX inspiration — approved reference for sales engagement
- Study the interaction patterns in [LEMLIST_UI_UX_INSPIRATION.md](LEMLIST_UI_UX_INSPIRATION.md) when designing M14 Sales Engagement Studio, M27 workflow/form/email builders, M29 reporting and M30 contextual agent interfaces.
- Reinterpret visual sequence canvases, guided campaign setup, unified conversations, templates, contextual editing panels and actionable reporting using **our own** premium Parallels & Meridians design system. Avoid copying external UI or assets.
- Carry reusable interaction primitives across relevant modules and desktop/mobile experiences; preserve agent-first workflow execution, permissions, approvals, subscription locks and manual fallback.
- UI inspiration is approved; prototype and implementation are not yet completed.

## Canonical 40-module screen and subscreen inventory (2026-12-20)
The complete screen-level information architecture, module-by-module subscreens, shared design families, navigation, agent-first UX contract, prototype gates and acceptance standard are now in **[MASTER_SCREEN_SUBSCREEN_ARCHITECTURE.md](MASTER_SCREEN_SUBSCREEN_ARCHITECTURE.md)**. Treat it as the primary current screen inventory, with this blueprint as background and shared interaction guidance. These are specifications, **not approved high-fidelity visuals or implemented interfaces**. Use PnM Talent as the customer-facing name and verify the owner-confirmed final Connected Work logo assets before implementation.

## Airtable and Notion inspiration — cross-module design reference
Use [AIRTABLE_NOTION_UI_UX_REFERENCE.md](AIRTABLE_NOTION_UI_UX_REFERENCE.md) and [AIRTABLE_NOTION_CAPABILITY_ADAPTATION.md](AIRTABLE_NOTION_CAPABILITY_ADAPTATION.md) when completing M01 shared app shell, M07 data/knowledge workspace infrastructure and relevant module screens. Reinterpret Airtable's data views and interface composition plus Notion's rich pages, contextual knowledge, linked views and collaboration with original Parallels & Meridians styling. Do not copy their interfaces or introduce a 41st module. Source implementation remains pending.
