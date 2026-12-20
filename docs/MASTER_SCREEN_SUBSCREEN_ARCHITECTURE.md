# Parallels & Meridians — Master Screen & Subscreen Architecture

**Status:** Master information architecture specification **created**; proposed UI structure requires design/prototype validation. Not high-fidelity designs, an interactive prototype, or implemented functionality.
**Date:** 2026-12-20
**Scope:** All **40 locked modules**, across Connected Work and separately priced **PnM Talent**. **No 41st module.**
**Owners:** ChatGPT produces specifications; OpenCode implements; Codex independently reviews; GitHub records authoritative versions. Worktrees/file ownership per development protocol.

## 1. Product and UX north star

**An agent-first operating layer for real businesses—not a bundle of 40 traditional SaaS tools.** Every applicable screen supports human-operated, AI-assisted and governed agent-executed flows, using the same permissioned business records and domain APIs. Agent work is transparent, reversible where possible, explainable, auditable and subject to approvals. End-user outcomes and reliability take precedence over screen counts.

Global public brand **Parallels & Meridians — Connected Work**, product slogan **Your People. Your Work. One Platform.** Use the owner-confirmed final Connected Work logo assets from the project source assets when verified; do not reconstruct an approximate icon or assume the ZIP has been added to GitHub. PnM Talent is the customer-facing name for M36–M40 and has independent membership entitlements.

## 2. Global navigation and app shell

### 2.1 Navigation model

| Shell area | Desktop | Tablet | Mobile |
|---|---|---|---|
| Global identity | Branded app header; organization/role switcher | Compact switcher | Account and context sheet |
| Primary navigation | Collapsible left rail + labeled sections | Icon rail + flyout | Task-first bottom navigation; contextual menu |
| Search and command | Global command bar, recent tasks, scope chips | Expandable search overlay | Fullscreen search |
| Main workspace | Responsive grid, tabs, resizable split panes | 1–2 panes | One focused task pane |
| Context | Right contextual panel: activity, record insight, AI | On-demand drawer | Fullscreen sheet |
| Notifications/approvals | Persistent indicators and queue | Compact drawer | Inbox / push where enabled |
| Agent supervision | Outcome/delegate action, live run state, approval prompts | Agent task drawer | Task cards, approvals, handoff |
| Configuration | Accessible via admin role and context | Settings drawer | Focused admin flows |

Suggested top-level groups: **Home / My Work; People (M08–M13); Commercial (M14–M18); Operations (M19–M25); Customers & Automation (M26–M28); Intelligence & Agents (M29–M31); PnM Talent (M36–M40); Settings / Platform (M02–M07, M32–M35 by authorization).** These are information architecture defaults, not hardcoded tenant navigation; tenant admins can personalize allowed items, not override permissions.

### 2.2 Route and screen identifier rules

- Use stable identifiers such as `m14.crm.leads.list`, `m14.crm.lead.detail`, `m27.automation.sequence.builder`, `m30.agents.run.review`, `m36.talent.membership.checkout`; routes are implementation decisions, not fixed URL commitments.
- Screen depth: **Area → Workspace → View → Record/Task → Drawer/Modal/Full-screen flow**. Avoid deeply nested navigation and duplicated authoritative records.
- Support persistent filters, shareable scoped URLs, back/forward behavior, breadcrumbs, saved views, keyboard/command navigation and sensible cross-module deep links.
- Independent access controls: role permission, tenant context, subscription entitlement, membership entitlement and location/record scope. A locked subscription feature is not the same as access denied.

## 3. Shared screen families (design once, reuse everywhere)

| Family | Component/interaction contract | Primary modules |
|---|---|---|
| S01 — Executive dashboard | Configurable KPI cards, trends, queues, drilldowns, actionable alerts, AI insight with evidence | M08, M14, M19, M29, M35 |
| S02 — Advanced records workspace | Virtualized grid, saved filters, sorts, columns, bulk actions, side preview, export rights | M08, M14, M18, M22, M24 |
| S03 — 360° record detail | Identity header, timeline, related records, permissioned tabs, attachments, activity, actions | M08, M09, M14, M19, M22, M26 |
| S04 — Pipeline/board | Configurable statuses, drag/drop and keyboard alternative, SLA signals, task transitions | M09, M14, M16, M19 |
| S05 — Timeline/calendar | Timezone awareness, capacity, availability, conflicts, reschedule, publish | M11, M20, M23, M39 |
| S06 — Planning/map/dispatch | Resource lanes, map/timeline, route alternatives, conflicts, manual override | M20, M31 |
| S07 — Form/document editor | Schema-driven fields, conditional logic, autosave, validation, version/approval | M09, M15, M18, M27, M32 |
| S08 — Workflow visual canvas | Node palette, connected flow, inspector, simulation, versioning, publish/rollback | M10, M27, M30 |
| S09 — Inbox/collaboration | Assigned conversation queue, thread, record context, permitted replies, activity | M14, M26, M27, M38 |
| S10 — Field/mobile execution | Guided checklist, offline queue, photos, signatures, GPS where allowed, synchronization | M13, M21, M24 |
| S11 — Transaction/finance | Line items, approvals, tax/currency, version audit, reconciliation, exceptions | M15–M18, M36 |
| S12 — Analysis/report | Metric definitions, visualizations, filters, comparisons, explainability, record drilldowns | M16, M29, M31 |
| S13 — Agent control center | Agent identity, goal, plan, tools, consent/approval, state, evidence, budget, intervention | M07, M27, M30 |
| S14 — Settings/configuration studio | Role/tenant-aware editable schemas, preview, diff, version, publish, rollback | M03–M07, M27, M32 |
| S15 — Public/member portal | Accessible onboarding, profile, requests, messages, transactions, help | M26, M32, M36–M40 |
| S16 — Ops/quality console | Environments, jobs, runs, alert severity, audit/CI evidence, controlled action | M33–M35 |

## 4. All 40 modules — canonical screen and subscreen inventory

Each row establishes *a proposed screen inventory*, not a claim that those pages exist. Screen names are customer-facing unless platform-internal. Workflow examples are used to prioritize high-fidelity prototypes and end-to-end acceptance.

### M01 — Project Setup & Architecture

**Area:** Platform Engineering · **Navigation:** Foundation / Design system

**Primary screens:** **Application shell** · **Design system studio** · **Component showcase** · **Developer diagnostics** · **Feature inventory**.

**Subscreens, tabs and focused flows:** Shell variants and role switching; component states and tokens; breakpoint previews; accessibility review; feature routing/flag register.

**Critical end-to-end journey:** Desktop, tablet, mobile shell; app navigation; agent action shell; permission and entitlement exemplars.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M02 — Authentication & Identity

**Area:** Identity · **Navigation:** Identity / Access

**Primary screens:** **Sign in** · **Registration/invitation** · **MFA** · **Account security** · **Sessions & devices** · **Recovery**.

**Subscreens, tabs and focused flows:** SSO entry; passwordless/password reset; MFA setup/recovery; profile security; revoke session; security events.

**Critical end-to-end journey:** User accepts invite → enrolls MFA → joins allowed organization; unauthorized states.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M03 — Multi-Tenancy & Organizations

**Area:** Organization · **Navigation:** Settings / Organization

**Primary screens:** **Organization switcher** · **Organization overview** · **Company profile** · **Locations/branches** · **Departments** · **Tenant administration**.

**Subscreens, tabs and focused flows:** Create/join company; switch context; branches/teams hierarchy; data residency/retention settings; organization billing linkage; tenant isolation diagnostics.

**Critical end-to-end journey:** Switch tenant without leaking context or access; configurable business hierarchy.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M04 — Roles, Permissions & Panels

**Area:** Governance · **Navigation:** Settings / Permissions

**Primary screens:** **Roles list** · **Role editor** · **Permission matrix** · **Access requests** · **Approval policies** · **Role panels**.

**Subscreens, tabs and focused flows:** Policy simulator; user assignments; conditional scopes; delegated agent permissions; permission-denied view; audit diffs.

**Critical end-to-end journey:** Role change revokes UI/API/tool access; human approval gate.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M05 — Multilingual & International Settings

**Area:** Localization · **Navigation:** Settings / Localization

**Primary screens:** **Locale dashboard** · **Languages** · **Translation workspace** · **Currency & tax locales** · **Regional settings**.

**Subscreens, tabs and focused flows:** Translation keys and review; language fallback; time zone/date settings; regional formatting preview; RTL readiness assessment; translation publishing.

**Critical end-to-end journey:** FR/EN/ES/IT/DE across screen, forms, messages and exports.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M06 — Subscription & Billing Engine

**Area:** Billing · **Navigation:** Settings / Subscription

**Primary screens:** **Plan catalogue** · **Plan comparison** · **Subscription overview** · **Usage & credits** · **Billing history** · **Platform pricing console**.

**Subscreens, tabs and focused flows:** Trial/upgrade/downgrade; accessible locked-feature explanation; Stripe checkout/portal; invoice detail; metering; feature-entitlement editor.

**Critical end-to-end journey:** Plan change → entitlement and usage enforcement → consistent cross-device locks.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M07 — Shared Platform Services

**Area:** Shared services · **Navigation:** Shared / Services

**Primary screens:** **Global search** · **Notifications center** · **Task/approval inbox** · **Document library** · **Activity/audit** · **Workspace preferences**.

**Subscreens, tabs and focused flows:** Search result permissions; notification settings; files preview/version; attachment/share; user task delegation; event trail; cross-module agent job status.

**Critical end-to-end journey:** One shared cross-module notification, task, file and audit substrate.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M08 — HRMS Core People

**Area:** People · **Navigation:** People / HR

**Primary screens:** **People dashboard** · **Employee directory** · **Employee profile** · **Teams/organization chart** · **HR documents** · **HR settings**.

**Subscreens, tabs and focused flows:** Employee timeline, compensation protected tab, skills, emergency contacts, documents, leave overview; custom fields; restricted access.

**Critical end-to-end journey:** Create employee with tenant isolation and role-specific data visibility.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M09 — Recruitment & ATS

**Area:** Hiring · **Navigation:** People / Recruitment

**Primary screens:** **Hiring overview** · **Vacancies** · **Candidate pipeline** · **Candidate profile** · **Interview center** · **Talent pools** · **Recruiting analytics**.

**Subscreens, tabs and focused flows:** Job posting/editor; application details; scorecards; structured AI interview invitation; evidence review; interview scheduling; decision log; candidate privacy controls.

**Critical end-to-end journey:** Vacancy → candidate → optional AI screening → human decision → M10 onboarding.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M10 — Employee Lifecycle

**Area:** People operations · **Navigation:** People / Lifecycle

**Primary screens:** **Lifecycle overview** · **Onboarding journeys** · **Offboarding journeys** · **Employee transitions** · **Lifecycle templates**.

**Subscreens, tabs and focused flows:** Task checklists; document/equipment handoff; manager approvals; identity/permissions provisioning; guided AI assistant; completion evidence.

**Critical end-to-end journey:** Offer accepted → approvals → employee setup → timed onboarding tasks.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M11 — Workforce Scheduling

**Area:** Scheduling · **Navigation:** People / Scheduling

**Primary screens:** **Scheduling board** · **Team calendar** · **Capacity planner** · **Shift templates** · **Availability** · **Schedule approvals**.

**Subscreens, tabs and focused flows:** Shift details; coverage conflicts; drag/drop with keyboard alternative; employee preferences; publish/reassign; swap requests; optimization preview.

**Critical end-to-end journey:** Demand → draft roster → conflicts → manager approval → publish.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M12 — Attendance & Timesheets

**Area:** Time · **Navigation:** People / Time

**Primary screens:** **Clocking center** · **Timesheet grid** · **Timesheet detail** · **Approval queue** · **Exceptions** · **Time reports**.

**Subscreens, tabs and focused flows:** Clock in/out; project/job allocation; overtime/absence; geolocation where authorized; correction request; payroll export.

**Critical end-to-end journey:** Time capture → corrections → approval → project costing and reporting.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M13 — Employee Mobile Portal

**Area:** Employee mobile · **Navigation:** People / Employee portal

**Primary screens:** **My day** · **My schedule** · **Tasks** · **Time tracking** · **Expenses & receipts** · **Requests** · **Messages**.

**Subscreens, tabs and focused flows:** Offline queue/sync; mileage/receipt OCR; expense claim submit; payslip/doc access where supported; push notifications; mobile task handoff.

**Critical end-to-end journey:** Mobile expense receipt → policy validation → approval → payable status.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M14 — CRM & Sales Pipeline

**Area:** Commercial · **Navigation:** Commercial / CRM

**Primary screens:** **CRM overview** · **Leads & prospects** · **Companies & contacts** · **Sales pipeline** · **Opportunities** · **Sales Engagement Studio** · **Inbox** · **Signals** · **Revenue agents** · **CRM analytics**.

**Subscreens, tabs and focused flows:** Lead/profile 360; duplicate merge; ICP filters; agent-researched fields; sequence enrollment; communication context; deal activity; campaign preview/approval; next-best-action.

**Critical end-to-end journey:** Form → prospect → campaign → reply → qualified opportunity → quote.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M15 — Quotes & Estimates

**Area:** Commercial · **Navigation:** Commercial / Quotes

**Primary screens:** **Quotes overview** · **Quote builder** · **Quote templates** · **Pricing rules** · **Approval queue** · **Customer proposals**.

**Subscreens, tabs and focused flows:** Line editor; margin/discount; tax/currency; terms/attachments; quote versions; electronic acceptance integration; convert to order/invoice.

**Critical end-to-end journey:** Qualified deal → AI-assisted quote → policy approval → customer acceptance.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M16 — Projects & Job Costing

**Area:** Delivery · **Navigation:** Commercial / Projects

**Primary screens:** **Project portfolio** · **Project workspace** · **Project plan/Gantt** · **Tasks/Kanban** · **Resource budgets** · **Job costing** · **Risks**.

**Subscreens, tabs and focused flows:** Milestones/dependencies; labor/material allocation; expense rebilling; progress; cost vs budget; change requests; AI variance summary.

**Critical end-to-end journey:** Approved project → allocation → time/expenses → margin reporting.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M17 — Invoicing & Payments

**Area:** Finance · **Navigation:** Commercial / Finance

**Primary screens:** **Finance overview** · **Invoices** · **Invoice editor** · **Payment status** · **Receivables** · **Reimbursements** · **Finance reporting**.

**Subscreens, tabs and focused flows:** Tax validation; issue/send; credit notes; provider payment link; aging and reminders; reimbursement payable ledger without direct money movement; reconciliation review.

**Critical end-to-end journey:** Quote/order → invoice → authorized payment status → auditable follow-up.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M18 — Purchasing & Suppliers

**Area:** Procurement · **Navigation:** Commercial / Purchasing

**Primary screens:** **Procurement overview** · **Supplier directory** · **Purchase requisitions** · **Purchase orders** · **Supplier invoices** · **Expense policies** · **Budget approvals**.

**Subscreens, tabs and focused flows:** Supplier profile; approval matrix; PO lines; invoice OCR and match; receipt/stock linkage; variance; document attachments.

**Critical end-to-end journey:** Stock threshold → requisition → PO approval → receiving → invoice matching.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M19 — Field Service Management

**Area:** Service operations · **Navigation:** Operations / Field service

**Primary screens:** **Service overview** · **Work orders** · **Job queue** · **Service cases** · **Customer locations** · **Job templates**.

**Subscreens, tabs and focused flows:** Work order details; scope/tasks; equipment; SLA flags; dispatch readiness; photos; customer updates; technician handoff.

**Critical end-to-end journey:** Customer request → triage → work order → dispatch → closure.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M20 — Planning & Dispatch

**Area:** Dispatch · **Navigation:** Operations / Dispatch

**Primary screens:** **Dispatch command center** · **Map & route board** · **Resource timeline** · **Unassigned jobs** · **Schedule optimization** · **Exceptions**.

**Subscreens, tabs and focused flows:** Drag/assign; technician capacity; travel time; route alternatives; conflict alerts; human override; publish jobs; ETA notifications.

**Critical end-to-end journey:** Work orders → optimized proposed assignments → human approval → technician route.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M21 — Technician Field Execution

**Area:** Field mobile · **Navigation:** Operations / Technician

**Primary screens:** **My jobs** · **Job detail** · **Guided checklist** · **Parts used** · **Evidence capture** · **Completion & signature** · **Offline sync**.

**Subscreens, tabs and focused flows:** GPS/navigation handoff; work logs; camera; signature; safety checks; stock issue; offline conflict resolution; proof of service.

**Critical end-to-end journey:** Assigned job → offline execution → signed completion → billing.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M22 — CMMS & Asset Management

**Area:** Assets · **Navigation:** Operations / Assets

**Primary screens:** **Asset portfolio** · **Asset register** · **Asset detail** · **Maintenance history** · **Asset hierarchy** · **Asset documents**.

**Subscreens, tabs and focused flows:** Meter/condition; warranties; locations; spare parts; inspection history; alerts; audit and QR scanning.

**Critical end-to-end journey:** Register asset → maintenance activity → lifecycle evidence.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M23 — Preventive Maintenance

**Area:** Maintenance · **Navigation:** Operations / Maintenance

**Primary screens:** **Maintenance plans** · **Maintenance calendar** · **Checklist templates** · **Work order generation** · **Compliance overview** · **Plan analytics**.

**Subscreens, tabs and focused flows:** Cadence/rule setup; meter-based triggers; forecast; parts prep; overdue alert; release/approval; service history.

**Critical end-to-end journey:** Due maintenance → work order → dispatch → proof and history.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M24 — Inventory & Stock Management

**Area:** Inventory · **Navigation:** Operations / Inventory

**Primary screens:** **Inventory dashboard** · **SKU catalogue** · **Stock by location** · **Transactions** · **Transfers** · **Replenishment** · **Dealer orders** · **Stock intelligence**.

**Subscreens, tabs and focused flows:** SKU detail; unit variants; batches/expiry/serials; reservations; stock count; FEFO/recall controls; warehouse transfers; low-stock mobile report.

**Critical end-to-end journey:** Dealer shortage → replenishment → approved delivery and proof.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M25 — Service Contracts & SLAs

**Area:** Contracts · **Navigation:** Operations / Contracts

**Primary screens:** **Contracts overview** · **Contract register** · **Contract builder** · **SLA policies** · **Entitlement checks** · **Renewal pipeline**.

**Subscreens, tabs and focused flows:** Customer contract; service scope; covered assets; response timers; breach warnings; escalation; renewals and usage.

**Critical end-to-end journey:** Request → contract entitlement → SLA timer → tracked service.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M26 — Customer Portal

**Area:** Customer experience · **Navigation:** Customers / Portal

**Primary screens:** **Customer home** · **Requests/tickets** · **Orders** · **Quotes & invoices** · **Documents** · **Appointments** · **Messages**.

**Subscreens, tabs and focused flows:** Request form; case detail; order tracking; invoice view; authenticated file access; approval/acceptance; mobile self-service.

**Critical end-to-end journey:** Customer submits request → service/order workflow → status updates.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M27 — Communications & Automation

**Area:** Automation · **Navigation:** Customers / Automation

**Primary screens:** **Automation studio** · **Dynamic form builder** · **Email template builder** · **Campaign sequences** · **Unified inbox engine** · **Approval flows** · **Workflow activity**.

**Subscreens, tabs and focused flows:** Visual triggers/actions/conditions; dynamic form steps; channel preview; recipients/consent checks; simulation; versioning/publish/rollback; sequence suppression and pause.

**Critical end-to-end journey:** Form → lead → approved multichannel follow-up → human action.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M28 — API & Integrations

**Area:** Integrations · **Navigation:** Customers / Integrations

**Primary screens:** **Integration marketplace** · **Connections** · **API credentials** · **Webhooks** · **Data mappings** · **MCP tool gateway** · **Sync monitoring**.

**Subscreens, tabs and focused flows:** OAuth setup; scopes; connector health; field mappings; test event; replay; provider usage/limits; tool allowlists; external agent action approvals.

**Critical end-to-end journey:** Connect provider → scoped sync → error recovery → audit.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M29 — Reporting & Analytics

**Area:** Intelligence · **Navigation:** Intelligence / Analytics

**Primary screens:** **Analytics home** · **KPI dashboards** · **Report builder** · **Saved reports** · **Scheduled delivery** · **Agent performance** · **Revenue & spend analytics**.

**Subscreens, tabs and focused flows:** Metric definitions; drilldowns; filters; export rights; attribution methods; variance/forecast; agent costs and outcomes.

**Critical end-to-end journey:** Any business workflow → traceable metric → drilldown to records.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M30 — AI Assistance

**Area:** Agent operations · **Navigation:** Intelligence / AI Agents

**Primary screens:** **AI Agent Workspace** · **Agent registry** · **Agent profile** · **Task delegation** · **Execution monitor** · **Approval queue** · **Tool permissions** · **Agent evaluations**.

**Subscreens, tabs and focused flows:** Goal planner; proposed plan diff; tool/credential scopes; evidence/reason; run log; pause/cancel/human takeover; model routing and budgets.

**Critical end-to-end journey:** User delegates goal → agent plan → approval → audited execution → result.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M31 — Planning & Optimization Engine

**Area:** Optimization · **Navigation:** Intelligence / Optimization

**Primary screens:** **Optimization overview** · **Scenario builder** · **Constraints editor** · **Solver jobs** · **Results comparison** · **Explainability** · **Adoption tracking**.

**Subscreens, tabs and focused flows:** Vehicle routes; crew shifts; job assignment; inventory replenishment; cost vs service objectives; override; publish optimized proposal.

**Critical end-to-end journey:** Business data → scenario → solved options → approved execution.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M32 — Public Marketing Website

**Area:** Website studio · **Navigation:** Website / Public

**Primary screens:** **Website pages** · **Visual page builder** · **Themes & components** · **Forms/lead capture** · **Localization & SEO** · **Publishing** · **Website analytics**.

**Subscreens, tabs and focused flows:** Home/pricing/product pages; blocks; responsive preview; domain settings; draft/publish; redirects; social proof; lead mapping to CRM.

**Critical end-to-end journey:** Public form → CRM lead; site updated via governed dashboard publish.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M33 — VPS Deployment & Operations

**Area:** Operations control · **Navigation:** Platform / Ops

**Primary screens:** **Environment status** · **Release dashboard** · **Job/worker health** · **Logs** · **Backup/recovery status** · **Incident register** · **Secrets reference**.

**Subscreens, tabs and focused flows:** Nginx/OVH dedicated server status by authorized integration; deployment history; rollback controls; alert review; restore verification evidence.

**Critical end-to-end journey:** Deploy verified release without affecting other hosted sites.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M34 — QA, Security & Performance

**Area:** Quality · **Navigation:** Platform / Quality

**Primary screens:** **Quality dashboard** · **Test runs** · **Security findings** · **Performance metrics** · **Accessibility reviews** · **Release gates** · **Evidence library**.

**Subscreens, tabs and focused flows:** Test detail; tenant isolation checks; vulnerability triage; browser/mobile matrix; load test evidence; defect assignment.

**Critical end-to-end journey:** Change → CI/security/accessibility evidence → approve release.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M35 — Production Launch & Onboarding

**Area:** Launch · **Navigation:** Platform / Launch

**Primary screens:** **Launch readiness** · **Tenant onboarding** · **Data import** · **Setup checklist** · **Training hub** · **Adoption analytics** · **Support escalation**.

**Subscreens, tabs and focused flows:** Invite users; company setup; role/plan configuration; import mapping; training tours; pilot milestones; go-live approvals.

**Critical end-to-end journey:** New company → verified configuration → pilot → measured adoption.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M36 — PnM Talent Membership

**Area:** Talent · **Navigation:** PnM Talent / Membership

**Primary screens:** **Talent landing** · **Join/membership checkout** · **Membership account** · **Entitlements** · **Member billing** · **Member support**.

**Subscreens, tabs and focused flows:** Separate €250 one-time proposed membership; identity reuse; receipt; member verification; cancellation/refund policy view; not bundled automatically.

**Critical end-to-end journey:** Individual joins without SaaS tenant subscription.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M37 — Professional Profiles & Directory

**Area:** Talent · **Navigation:** PnM Talent / Profiles

**Primary screens:** **Talent directory** · **Professional profile** · **Profile editor** · **Search & discovery** · **Connections** · **Opportunity visibility**.

**Subscreens, tabs and focused flows:** Skills/credentials; privacy visibility; verification; availability; saved profiles; request connection; organization profile.

**Critical end-to-end journey:** Member profile → permissioned discovery → connection/opportunity.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M38 — Communities & Messaging

**Area:** Talent · **Navigation:** PnM Talent / Groups

**Primary screens:** **Groups directory** · **Group space** · **Feed/discussions** · **Direct messages** · **Notifications** · **Moderation**.

**Subscreens, tabs and focused flows:** Post composer; replies; files; group roles; report/appeal; mute and preferences; access by membership rights.

**Critical end-to-end journey:** Group conversation → mentorship/collaboration while respecting privacy.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M39 — Events, Learning & Mentoring

**Area:** Talent · **Navigation:** PnM Talent / Learning

**Primary screens:** **Events calendar** · **Event detail** · **Registration** · **Learning hub** · **Courses/resources** · **Mentorship matching** · **Session management**.

**Subscreens, tabs and focused flows:** Event ticket/RSVP; attendee messages; learning progress; mentor availability; session booking; follow-ups.

**Critical end-to-end journey:** Member discovers session → registers → attends → follow-up.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

### M40 — Member Benefits & Administration

**Area:** Talent admin · **Navigation:** PnM Talent / Benefits

**Primary screens:** **Benefits marketplace** · **Benefit detail** · **Claims/redemption** · **Member administration** · **Membership analytics** · **Partner management**.

**Subscreens, tabs and focused flows:** Offer eligibility; redeem/verify; member flags; support cases; partner contracts; benefit usage; entitlement enforcement.

**Critical end-to-end journey:** Member applies benefit → eligible redemption → auditable record.

**Reusable interaction requirements:** shared header/search; create/view/edit or task execution as applicable; contextual AI suggestions and supervised delegation when relevant; permission/entitlement states; audit; empty/loading/error/mobile states.

## 5. Agent-first interaction standard for every relevant module

1. **Outcome CTA:** Define an outcome/task in user language from the current business context. Never replace all manual controls with a chat interface.
2. **Plan preview:** Show data sources, affected records, steps, estimated external spend, model/agent and delegated credentials.
3. **Policy gate:** Validate tenant, role, explicit tool scope, consent, subscription quota, regulatory rules and human approvals before side effects.
4. **Execution timeline:** Queued → running → awaiting approval → completed / partial / failed / cancelled with resumable/idempotent operations.
5. **Evidence and exceptions:** Actual actions, source links, warnings, audit/event IDs, rollback/compensation where feasible and a human takeover.
6. **Cross-module deep links:** An agent result opens the underlying CRM order, time entry, stock movement, quote, dispatch job or membership record in the proper workspace.
7. **Model agnosticism:** Agents use bounded service APIs, not uncontrolled direct database writes, and support alternative model providers.

## 6. Cross-platform screen behavior

| Experience | Required behaviors |
|---|---|
| Desktop (>1200px as design target) | Multi-pane layouts, resizable inspector, dense-but-readable grid, keyboard navigation, strong information hierarchy |
| Tablet (~768–1200px) | Adaptive split layouts, collapsible inspectors, touch-friendly drag alternatives, stable drafts |
| Mobile (<768px) | Single-task flows, compact actions, bottom navigation, full-screen composer, offline field workflow, explicit sync/conflict status |
| PWA/offline | Cache only approved data; queue writes safely; prevent duplicate actions; show stale/offline states and sync failures |
| OS-specific packaging | Keep one shared backend/design language; adapt camera, notifications, biometrics and other integrations where supported |

Breakpoints are starting hypotheses to test, not strict product requirements. Accessibility: keyboard equivalents to drag/drop, focus state, screen reader descriptions, minimum useful touch targets, text contrast, reduced motion, localization and zoom.

## 7. Configurability and subscription states

- Admin-managed navigation visibility, role-based dashboards, fields, forms, tables, templates, communications, workflows, agent policies, branding and widgets. No tenant-specific data or industries hardcoded into templates.
- Security-critical rules and data models remain in tested version-controlled code; never let a visual editor execute arbitrary untrusted code.
- Plans: **Evolve, Elite, Enterprise, Eminence**. Unavailable features remain discoverable with subtle, accessible translucent locks and clear upgrade context, but no restricted resource data is exposed.
- Server enforces access/plan/membership/usage; showing a lock never substitutes for authorization. Distinguish trial, over quota, policy denied, subscription locked and provider offline.
- PnM Talent member access and one-time membership billing are separate from SaaS plan entitlements; €250 one-time is proposed, not finalized.

## 8. Proposed master UI design system contract

- Brand: original final **Connected Work** logo assets (verify exact supplied ZIP/original and licensing before loading into source); no reconstructed substitute.
- Initial palette from brand document: navy `#17243A`, lavender `#7775D8`, off-white `#F8F9FC`; define semantic tokens for primary, accent, backgrounds, foreground, border, status, focus and elevation in both light/dark themes.
- Typography: consistent accessible scale, dense but legible data UI, clear headings and quiet metadata. Select production fonts only after review; no copied competitor identity.
- Components to prototype first: app shell, side navigation, command palette, page toolbar, data grid, status chip, chart, 360° record panel, tabs, drawer, confirm, file upload, visual canvas, inbox, approval card, agent run timeline, toast/notification, permission/entitlement lock.
- Inspiration (patterns only): lemlist for campaign/inbox sequences; Linear for interaction polish; Stripe Dashboard for clarity; Figma for advanced workspace; don't copy assets or reproduce screens.
- Every component has states: default, hover, focus, active, selected, loading, saving, empty, error, disabled, permission denied, entitlement locked, approval pending, offline/sync conflict and success.

## 9. Prototype roadmap — precise design gates

| Gate | Required design deliverables | Verification |
|---|---|---|
| G0 — M01 foundation | Original brand tokens; responsive app shell; nav architecture; 40-module screen inventory; shared components; agent-first action anatomy | Desktop/tablet/mobile renders, accessibility smoke test, roles/plans navigation review |
| G1 — Enterprise core screens | Executive home; advanced grid; 360° record; pipeline/board; agent control/approval | Realistic data and keyboard/mobile interactions |
| G2 — Revenue and communications | CRM; campaign/sequence visual builder; dynamic form/email editor; unified inbox; quote flow | Prospect → sequence → reply → qualified opportunity → quote, with manual+agent control |
| G3 — Operations and mobile | Inventory; dispatch map/timeline; technician mobile; expenses/receipts | Shortage → replenishment → delivery; offline field capture/sync |
| G4 — People and Talent | HR directory/profile; ATS interview; shift/time; PnM Talent profile/events/membership | Candidate → onboarding; independent membership checkout |
| G5 — Intelligence, website and ops | Analytics, optimization, website studio, admin/ops consoles | Permission, entitlements, publish/rollback and deployment evidence |

**Implementation sequence:** screen specification → low-fidelity flow → high-fidelity representative states → interactive test → OpenCode implementation → Codex review → browser/mobile accessibility testing → verified commit. Module-specific screens may be implemented progressively; do *not* hold all 40 modules until hundreds of mockups are finished.

## 10. Standard acceptance record for each screen/subscreen

Record a checklist or issue with: `screen_id`; module/owner; primary user roles; business outcome; entry/exit/navigation; data/API contracts; states; keyboard/mobile behavior; localized labels; consent/permission/entitlement checks; relevant agent actions + approval boundaries; metric/evidence; design status; implemented SHA; test evidence; release state.

Do not mark **Design approved** before actual review of high-fidelity visuals and interaction; don't mark **Built** before functional backend/frontend; don't mark **Released** before deployment verification. Proposed screens need implementation evidence, not just generated descriptions.

## 11. Reference material already approved

- [MASTER_WIREFRAME_BLUEPRINT.md](MASTER_WIREFRAME_BLUEPRINT.md) — prior conceptual blueprint.
- [AGENT_FIRST_PRODUCT_ARCHITECTURE.md](AGENT_FIRST_PRODUCT_ARCHITECTURE.md) — governing outcome-led interaction architecture.
- [AI_AGENT_CONTROL_PLANE_TODO.md](AI_AGENT_CONTROL_PLANE_TODO.md) — identity, permissions and agent governance.
- [DYNAMIC_FORMS_EMAIL_AUTOMATION_TODO.md](DYNAMIC_FORMS_EMAIL_AUTOMATION_TODO.md) — M27 visual builder and automation.
- [LEMLIST_UI_UX_INSPIRATION.md](LEMLIST_UI_UX_INSPIRATION.md) — interaction inspiration for revenue UI.
- [LEMLIST_SALES_ENGAGEMENT_TODO.md](LEMLIST_SALES_ENGAGEMENT_TODO.md) — 25 sales engagement capabilities.
- [DEVELOPMENT_EXECUTION_PROTOCOL.md](DEVELOPMENT_EXECUTION_PROTOCOL.md) — implementation and QA standard.

**Status at authoring:** canonical information architecture defined across all 40 modules; **high-fidelity screens and interactive prototypes remain to be designed and owner-reviewed**.

## Airtable + Notion-inspired shared workspace patterns (2026-12-20)
- The full approved research-to-module mapping is at [AIRTABLE_NOTION_CAPABILITY_ADAPTATION.md](AIRTABLE_NOTION_CAPABILITY_ADAPTATION.md); the detailed original UI/UX design contract is at [AIRTABLE_NOTION_UI_UX_REFERENCE.md](AIRTABLE_NOTION_UI_UX_REFERENCE.md).
- Extend M01/M07 shared screen families with saved multi-view record grids, linked canonical records, safe custom-field/interface composition, rich block document editor, verified knowledge hub, comments/mentions and grounded contextual AI.
- Representative new prototype screens **D01–D08** expand the G0/G1 foundation; do not design a separate data app, Notion clone or 41st module. Preserve business domain invariants, server-enforced permissions and tenant isolation.
- All additions are documented requirements and proposed designs, **not approved high-fidelity visuals or implemented software**.
