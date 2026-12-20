# Codex Engineering Contract — Parallels & Meridians

This file is a standing instruction for Codex across all 40 modules. Read it before planning or editing any module.


## Mandatory development execution methodology

Before beginning any implementation, read and follow [docs/DEVELOPMENT_EXECUTION_PROTOCOL.md](docs/DEVELOPMENT_EXECUTION_PROTOCOL.md). It is the project's adopted **Universal Subagent Delegation & Accelerated Development Protocol** and applies to all 40 modules, shared infrastructure, the public website, mobile experiences, integrations and release work.

**Required execution method:** VERIFY → REUSE → DELEGATE → PARALLELIZE → IMPLEMENT → INTEGRATE → TEST → DELIVER.

- The lead orchestrator is accountable for actual implementation, integration, end-to-end verification and Git delivery, not merely plans or delegation.
- Verify current repository, branch, SHA and working tree; reuse existing code, architecture, contracts, components and valid acceptance evidence before changing anything.
- Delegate independent implementation work to real subagents **when supported and useful**, with explicit file ownership, dependencies, acceptance criteria and test requirements. Roles may cover architecture, backend, frontend/UX, integrations, QA/security/performance and DevOps. Do not invent subagent activity or spawn unnecessary agents.
- Parallelize independent tasks without concurrent edits to shared files; establish interfaces first and integrate continuously. If subagents are unavailable, execute substantial integrated batches sequentially.
- Deliver complete functional workflows (UI, APIs, persistence, authorization, validation, errors, feedback, integrations and tests); no fake buttons, placeholders or mock-only completion claims.
- Continue through related unfinished requirements within available execution capacity. Routine checks, commits and passing tests are checkpoints, not automatic stop conditions.
- Use focused tests and meaningful integration/regression/browser acceptance; report only tests actually run and results actually observed.
- Optimize time, credits, compute and storage by avoiding redundant discovery, duplicate builds, unnecessary worktrees and excessive documentation.
- Existing production data, shared OVHcloud websites, DNS, SSL, mail and unrelated services must remain intact. Production deployment, destructive changes and rollback must follow the approved scope and release safeguards.
- Report actual changed files, agents used, tests, browser evidence, Git SHA, commit/push/deployment status, verified gaps and genuine blockers. Distinguish implemented, tested, committed, deployed and owner-verified.
- This methodology complements the product quality and architecture requirements in this file. Where execution speed conflicts with tenant isolation, security, production safety or truthful verification, those essential controls still apply.

## Product objective
Build Parallels & Meridians as a premium international, enterprise-class, multi-tenant Business Operating System. Benchmark the ambition for depth, polish, reliability, automation and extensibility against established enterprise suites such as Salesforce and SAP, without claiming feature parity or certification. All 40 modules remain in scope. This is a new product; do not claim unimplemented functionality exists.

## Non-negotiable quality bar
- Never deliver basic/mid-tier CRUD as a completed module, toy examples, mock-only dashboards, disconnected screens or fake integrations.
- Build the complete defined business workflow with appropriate enterprise UI (Kanban, scheduling, dispatch, timeline, advanced grids, dashboards) and role-specific experiences. Do not force Kanban where it does not fit.
- Include automation, approvals, notifications, escalations, configurable stages/rules, exception paths, bulk actions, audit, accessibility and five launch languages (FR, EN, ES, IT, DE).
- Mobile-first where operationally relevant: installable PWA, offline-safe workflows, push where supported, camera/barcode features as required. Validate whether native store apps are required.
- Multi-tenant isolation, least-privilege RBAC, MFA/verification via shared identity, strong validation, transactional integrity, idempotency, indexed queries, pagination, caching, queues, monitoring and performance testing.
- AI features must have tenant-safe scoped tools, approval boundaries, audit, human oversight, retry and cost limits.
- A feature is done only when real end-to-end workflows, failures and permissions are tested. Explicitly document any blocked dependency; do not pretend it is operational.

## Reuse the shared platform; do not repeatedly rebuild infrastructure
- M01 owns architecture, CI/CD and foundational conventions.
- M02 owns authentication, verification, MFA and identity.
- M03/M04 own organizations, tenant boundaries, authorization and panels.
- M05 owns localization.
- M06 owns subscriptions and Stripe integration.
- M07 owns shared files, events, notifications, audit, queues and support primitives.
- Other modules must integrate with these shared services instead of implementing parallel systems.
- When a dependency is not yet implemented, define a stable interface and integration test/contract, and mark the end-to-end flow pending rather than building a fake substitute.

## Locked stack and services
Python, Django, Django REST Framework, Django Unfold for admin, HTMX and Tailwind for SaaS UX, selective React for genuinely complex views, MySQL 8.4 LTS, Redis/Celery, S3-compatible file storage, external AI APIs, Google OR-Tools, Nginx, GitHub/GitHub Actions, Codex CLI on Mac. Stripe for payments. OVHcloud for hosting; exact hosting plan not yet selected. Do not switch to Rust or Laravel for the core without explicit approval.

## Industry independence
No hardcoded rice, batteries, medicine or other default product names. Configurable product code/SKU, name, unit, quantities, locations, dealers, shops, agencies and stock-to-delivery workflows. Optional battery serial/warranty, food batch/expiry, pharmacy batch/recall/authorization safeguards, etc. Regulated medicine workflows require jurisdiction-specific compliance validation before enabling.

## One consolidated module prompt — execution discipline
For each module: inspect repository and prior specifications; produce an implementation plan; implement models, migrations, services, APIs, UI, automation, mobile, permissions, audit and integrations; add comprehensive tests; run checks and fix issues; document remaining gaps and provide an honest completion report. Use a feature branch/PR when feasible. Never claim enterprise readiness based solely on code generation or a passing unit test.

## Premium brand
Always use the public name Parallels & Meridians, tagline “Your People. Your Work. One Platform.” and coherent design tokens navy #17243A, lavender #7775D8, off-white #F8F9FC. Prioritize exceptional customer experience and commercial value; infrastructure work should be bounded and justified by real security, reliability, capacity or compliance needs.

## Non-negotiable north star — agent-first operating layer

**Parallels & Meridians — Connected Work is an agent-first operating layer for real businesses, not a bundle of 40 traditional SaaS applications.** This principle governs architecture, product design, module specifications, implementation and acceptance across **all 40 modules**.

For every module and workflow:
- Design three coherent operating modes where relevant: human-operated, AI-assisted and permissioned agent-executed; retain complete human control.
- Expose reliable, tenant-isolated domain data and validated business actions through stable, permission-checked service/tool contracts that agents can use across modules.
- Design for end-to-end business outcomes, including cross-module orchestration, state, approvals, retries, audit, exception handling and measurable results—not merely CRUD screens or a chatbot.
- Use model-agnostic AI integration; avoid dependency on a single LLM provider. Keep core business rules and records deterministic, versioned and testable.
- Require agent identity, delegated authority, least privilege, policy checks, transparent activity and human approval for consequential actions.
- Make AI useful in the actual work surface, with supervision, override and graceful manual fallback. Never label unimplemented agents as production-ready.
- Evaluate module completeness against at least one realistic connected workflow and measurable business outcome, not only isolated UI or API tests.

See [docs/AGENT_FIRST_PRODUCT_ARCHITECTURE.md](docs/AGENT_FIRST_PRODUCT_ARCHITECTURE.md) for the architecture decision and related agent governance backlogs.

## Mandatory UX/screen architecture reference (40 modules)
Before creating or modifying end-user module screens, read **[docs/MASTER_SCREEN_SUBSCREEN_ARCHITECTURE.md](docs/MASTER_SCREEN_SUBSCREEN_ARCHITECTURE.md)** and the linked master wireframe/design specifications. Preserve the canonical shared screen families, role/plan states, agent-first human/AI/agent interactions, cross-platform patterns and module-to-subscreens mapping; refine it when validated requirements change. Do not equate the screen inventory with approved visual designs or shipped UI. First build an original M01 shared design system and responsive app shell; then implement each module's complete workflows and verify screens with browser/mobile evidence.

## Mandatory shared data/knowledge UX references — Airtable and Notion adaptations
Before creating generic data grids, configurable interfaces, custom fields, relational/linked views, rich document editors, wiki/knowledge hubs or AI-generated workspace configurations, read **[docs/AIRTABLE_NOTION_CAPABILITY_ADAPTATION.md](docs/AIRTABLE_NOTION_CAPABILITY_ADAPTATION.md)** and **[docs/AIRTABLE_NOTION_UI_UX_REFERENCE.md](docs/AIRTABLE_NOTION_UI_UX_REFERENCE.md)**. Implement reusable secure primitives in M01/M07 and integrate with existing M27/M29/M30 contracts; avoid parallel engines, unauthorized dynamic code, copied third-party UI and duplicated canonical business records. These documents describe planned features and UI inspiration, not implemented or owner-approved visual designs.

## PnM growth agent pack (OpenCode)
The ten named **PnM-** growth/communications subagent definitions are in `.opencode/agents/PnM-*.md`. They are scoped to planning, research, drafts, analytics and fact-checking, not autonomous production changes. Read [docs/agents/README.md](docs/agents/README.md), [docs/agents/PnM-growth-team.md](docs/agents/PnM-growth-team.md) and [docs/agents/PnM-team-memory.md](docs/agents/PnM-team-memory.md) for role routing, approved product facts and human approval rules. Do not confuse these roles with the engineering subagent protocol or with already-deployed customer-facing AI agents.
