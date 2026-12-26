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

## Background work

- **Nothing is lost when the queue is down.** The run row is saved with the work it describes. If publishing fails, the person sees that the work is waiting, and the scheduler publishes it within about 25 seconds of the queue returning. Lost messages are republished after 6 minutes.
- **Replays are safe** for actions that only change the database (rule 3). `dispatched_at`, `dispatch_attempts` and `dispatch_error` record each hand-over.
- **Tracing:** background audit events carry the ID of the request that caused them, including after a replay. Any Celery task gets the same ID in its logs. A run's own ID links all its requests.
- **Readiness:** `/readyz` returns 503 when the database, migrations, cache, queue, worker or scheduler fails. Workers report every 10 seconds and the scheduler every 15, so a stop shows after 45 to 60 seconds. `/healthz` covers the web process only. Do not start workers with `--without-heartbeat`.
- Run exactly one scheduler: `celery -A config beat`, or `worker -B` with a single worker.

Load balancers should decide deliberately which probe to use. With `/readyz`, a stopped worker also takes the web pages out of rotation, although they still work and save new runs.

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
- **Sign-in limits** use the address the web server sees. Behind Nginx that is the proxy until trusted proxy headers are configured (M33), so the limit is then per account. Guessing one password across many accounts is not limited yet (M02).
- **Cache outage:** sign-in and API calls fail while Redis is down, because their limits cannot be checked. Signed-in pages keep working. Use a separate Redis for the queue to limit the impact.
- **Approval form** identifies the step, not the exact preview shown. If a run fails and is retried while an old page is open, that page can approve the newer preview.
- **CI** runs on pull requests into `main`, on standard GitHub-hosted runners, as one job. Larger runners or paid minutes need the owner's approval.
- **Not tested:** load, screen readers by hand, Safari, Firefox.
