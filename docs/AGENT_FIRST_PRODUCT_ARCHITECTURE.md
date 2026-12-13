# Agent-First Product Architecture — Product Decision
Status: Approved strategic direction; architecture and UX requirements to be designed and implemented. Not an implemented feature.
Date: 2026-12-13

## Positioning
Parallels & Meridians — Connected Work is to be designed as an **agent-first Business Operating System**, where people and AI agents work together to accomplish business outcomes. Agent-first does **not** mean AI-only: users retain complete manual workflows and oversight.

## Platform-wide requirements
1. **Agent Workspace:** unified interface to delegate goals, track execution, inspect results, intervene and review completed work.
2. **Agent Registry:** configurable named specialized agents with identity, role, scoped permissions, available tools, limits and ownership.
3. **Agent Orchestration:** multi-step and cross-module workflows coordinating agents, deterministic services and human tasks, with retries, idempotency, state and recovery.
4. **Agent Governance:** tenant isolation, RBAC, approval checkpoints, audit logs, explanations, budgets/quotas, monitoring and safe failure behavior. Consequential actions must follow approval policies; no unchecked autonomous financial or hiring decisions.
5. **Agent-First UX:** outcome-focused delegation alongside full manual control in each relevant workspace; clearly distinguish proposed, pending approval, executed and failed actions.

## Integration with locked 40 modules
- **M07 Shared Platform Services:** agent identity, activity records, audit, notifications and shared task infrastructure.
- **M27 Communications & Automation:** event triggers, workflow routing, approvals and human-agent collaboration.
- **M28 API & Integrations:** secure tool/API contracts, scoped connectors and external action boundaries.
- **M30 AI Assistance:** agent registry, contextual reasoning, retrieval, user-facing agent workspace and AI evaluation.
- **M31 Planning & Optimization:** optimization recommendations and agent-assisted planning with human override.
- All other relevant modules expose permission-checked domain services and task-oriented UI; do not hardcode industry-specific agent workflows.
- Maintain modular service-oriented architecture and existing 40 modules; **do not create 40 independently deployed microservices** or a 41st module solely for agents.

## Illustrative cross-module workflow (not implemented)
Dealer stock falls below a configured threshold → Inventory Agent assesses replenishment → Sales Agent drafts order → Finance Agent checks exposure → Dispatch Agent proposes delivery plan → authorized manager approves as required → services execute approved actions, notify participants and track delivery.

## Delivery principles
- Design agent contracts, permissions and event/task interfaces from M01 onward, rather than bolt AI onto the product later.
- Small, bounded agent responsibilities with observable outcomes; coordinate agents only when needed.
- Prioritize trust, clarity, live tenant-scoped data and operational reliability over agent novelty.
- Use existing domain APIs and deterministic business rules for writes; agents must not bypass validation, approvals or audit.
- Track design, implementation, testing, release and production verification separately.

## Related plans
Read alongside docs/MASTER_WIREFRAME_BLUEPRINT.md, docs/AI_WORKFORCE_REQUIREMENTS.md, docs/AI_RECRUITMENT_AND_AGENTS_TODO.md and docs/DEVELOPMENT_EXECUTION_PROTOCOL.md.

## Governing product north star — all 40 modules
**The platform is an agent-first operating layer for real businesses, not merely 40 bundled SaaS applications.** Each relevant module must enable human operation, AI assistance and governed agent execution; expose safe domain actions; support cross-module business outcomes; and be evaluated against measurable customer value. Remain model-agnostic and preserve human supervision and manual fallback. This principle is mandatory from M01 onward and is referenced by root AGENTS.md.
