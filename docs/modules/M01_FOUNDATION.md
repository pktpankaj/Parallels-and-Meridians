# M01 — Foundation

**Status:** implemented and tested locally. Not deployed. Visual design not yet approved by the owner.

## What later modules must use

| Need | Use | Guarantee |
|---|---|---|
| Tenant-owned table | `apps.tenancy.models.TenantModel` | `Model.objects` returns only the active organization and raises without one. Saving into another organization raises. |
| Page | `@screen(permission, feature)` from `apps.shell.access` | Sign-in, organization, permission, plan and error handling. |
| API view | `required_permission`, `required_feature` | Denied by default. One error shape with a request ID. |
| Access question | `request.access.can()`, `.feature_state()`, `.require()` | "Denied by role" and "locked by plan" are always separate answers. |
| Business operation | `Action` in `<app>/actions.py` | People, APIs and agents run the same validated, permission-checked code. |
| Agent outcome | `Goal` and `AgentDefinition` in the same file | Allowlisted tools, plan preview, approvals, log, retry, stop. |
| Audit | `actor.record(...)` | Append-only, secrets redacted, tied to the request. |
| Operational switch | `apps.core.flags` | Per organization, audited. Never a substitute for permission or plan. |
| Styling | Tokens and components in `frontend/app.css` | Light, dark, density and organization colour work without extra code. |

`all_tenants` skips tenant filtering. Use it only in reviewed platform code.

## Agent run rules

`queued → running → awaiting approval → completed | partly completed | failed | cancelled`

1. An agent acts with the live authority of the person who delegated the work. It is re-read before every step.
2. A consequential step stops for a person who may approve and who holds the action's own permission. They see current and new values first. Both are checked again when the step runs.
3. A step and its result commit together under a row lock, so duplicate messages and crashes cannot apply it twice. A handler that calls an external system needs an outbox, because this guarantee covers the database only.
4. Repeating a request with the same key returns the same run.
5. Turning off the `agents.execution` switch stops every run before its next step.

The two included agents follow fixed rules. **No AI model is connected.** M30 can register a model-backed planner behind the same `Goal` contract.

## Acceptance journey

Manager enters a brand colour → agent checks contrast and corrects it → draft theme → owner sees before and after → approves → theme is live for the organization → owner restores an earlier version. The same steps work by hand in the Design system studio. Covered by `tests/test_agents.py` and `tests/e2e/journey.spec.ts`.

## Interfaces waiting for their module

| Module | What M01 provides | Still to build |
|---|---|---|
| M02 | Email sign-in with failure limit | Invitations, MFA, recovery, sessions |
| M03 | Organization, membership, switcher | Profile, branches, departments, administration |
| M04 | Five fixed roles, access preview | Custom roles, matrix, approval policies |
| M05 | FR, EN, ES, IT, DE interface text | Translation workspace, regional formats, per-user language |
| M06 | Entitlement catalogue and enforcement | Stripe, upgrades, usage limits. **Plan mapping is provisional.** |
| M07 | Audit record, activity view, saved views for one grid | Notifications, files, comments, shared data-view and document engines |
| M30 | Run engine, approvals, two rule-based agents | Models, agent registry, budgets, evaluation |

## Known gaps

- **Logo:** the approved files are not in the repository, so the product name is set in plain text and there is no app icon. Browsers may not offer to install the app until icons exist.
- **Translations** were machine-written and need a native review. Developer screens are English only.
- **Not built from the M01 list:** block editor, view switcher and interface composer labs, resizable panes, cell editing. They belong with the M07 data-view engine.
- **Offline** shows a safe page only. Field modules own offline work.
- **CI** is manual and has not been run, because automatic runs cost money.
- **Not tested:** load, screen readers by hand, Safari, Firefox.
