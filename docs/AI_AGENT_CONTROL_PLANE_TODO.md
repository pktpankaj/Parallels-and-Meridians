# AI Agent Control Plane & Governance — Development To-Do

Status: Approved for inclusion in the existing 40-module scope; not implemented.
Inspiration: Runlayer capability review. Build original Parallels & Meridians — Connected Work features; do not copy proprietary code or UI. Optional interoperability with external governance platforms, not a required vendor dependency.

## P0 — Foundation (before broad autonomous agent execution)
- [ ] M07/M30: Central AI Agent Control Plane and tenant-scoped Agent Registry with lifecycle, owners, configuration, status and kill switch.
- [ ] M02/M04/M30: Agent identities and scoped authorization; distinguish autonomous service identity from delegated on-behalf-of-user actions, with least privilege and revocation.
- [ ] M28/M30: Secure AI tool/API and MCP-compatible gateway with connector allowlists, schema validation, credential isolation, policy enforcement and per-tenant access boundaries.
- [ ] M04/M27/M30: Human approval checkpoints for sensitive actions; enforce permissions and approval policy on server-side execution.
- [ ] M07/M29: Immutable-enough append-only agent activity/audit records, traceable tool invocations, actor/delegator, inputs/outputs with sensitive-data redaction, decisions, failures and timestamps.

## P1 — Enterprise enablement
- [ ] M28/M30: Curated agent and connector catalog with versioning, trusted publishing, approval and tenant-specific enablement.
- [ ] M27/M30: Visual/natural-language agent workflow builder with preview, simulation, testing, versioning and controlled publishing; generated plans must be validated before activation.
- [ ] M07/M28/M30: Runtime security and data-loss prevention policies, prompt-injection defenses, tool-output trust boundaries, secret protection and anomaly alerts.
- [ ] M06/M29/M30: Agent execution quality, cost, token/tool usage, failure, time-saved and outcome/ROI analytics with configurable budgets and quotas.

## P2 — Broader enterprise visibility
- [ ] M28/M29/M30: Organization-wide discovery/inventory of authorized external AI tools and activity where connector permissions and customer deployment allow; avoid implying invisible or unrestricted monitoring.

## Cross-cutting acceptance requirements
- [ ] Tenant isolation, least privilege, policy-as-code or equivalent centrally administered rules, explicit approvals, observability, retry/idempotency and recoverable failures.
- [ ] Prevent agents from bypassing domain services, validation, audit or human approvals; consequential actions (e.g. payments, hiring) require applicable human authorization.
- [ ] Agent Control Center UX: Agent Registry, Access Policies, Agent Activity, Approvals, Tool Catalog and AI Performance. Dashboard-driven configuration with subscription entitlements and visible subtle locks for unavailable capabilities.
- [ ] Reuse the modular shared backend and existing 40 modules; do not create a 41st module or assume 40 separately deployed microservices.
- [ ] Runlayer itself may be evaluated as an optional enterprise integration only after checking API/embed/reseller capabilities and commercial terms; no mandatory dependency.
- [ ] Test cross-tenant access denial, delegated identity revocation, unauthorized tools, malicious prompt/tool output, approval rejection, audit completeness, provider outages and quota limits.

## Primary module mapping
M02 Authentication & Identity; M04 Roles, Permissions & Panels; M06 Subscription & Billing Engine; M07 Shared Platform Services; M27 Communications & Automation; M28 API & Integrations; M29 Reporting & Analytics; M30 AI Assistance.

## Related decisions
Read alongside docs/AGENT_FIRST_PRODUCT_ARCHITECTURE.md, docs/MASTER_WIREFRAME_BLUEPRINT.md and docs/DEVELOPMENT_EXECUTION_PROTOCOL.md.
