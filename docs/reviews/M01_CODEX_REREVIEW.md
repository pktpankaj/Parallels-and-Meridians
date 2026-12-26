# M01 independent engineering re-review handoff

**For Claude 1 · Local engineering review · NOT READY TO MERGE**

The verified remote tip of `origin/feature/m01-foundation` is `3b3a5769ea5eb7524dac1b8e67ef1d0fa507c1af`. The default branch is `origin/main` at `865fcfe3c907f06f76a04e536fbc62cf7d87fa16`. The prior independent test run covered `4d73babbd71d3e09a7f096e945db7bf1d4527e6c`. Comparing Git objects confirmed that the two intervening commits changed only `.github/workflows/ci.yml` and `docs/modules/M01_FOUNDATION.md`. The application and test sources cited below are identical at both commits. Paths and line ranges refer to the current remote tip. No P0 findings. Six P1 merge blockers remain.

**Evidence labels.** “Verified in source” means the current code was checked against the prior finding and the scenario follows from its control flow. It does not claim that the scenario was executed. Reproduction steps are acceptance scenarios for isolated test fixtures. The contextual delegation failure was also observed in Chrome during the original review. No new failure scenarios were executed for this handoff.

## P1 — Merge blockers

### P1-1 — Unbound tenant intent on mutations

- **Affected** — `apps/access/middleware.py:33–49`, `templates/agents/_plan.html:3–9`, `apps/shell/views.py:423–433,542–550`, `apps/agents/api.py:147–158`.
- **Root cause** — The browser plan shows its organization but does not bind it to the POST. Tenant-neutral mutations rely on the current session-selected tenant. Middleware selects the first remaining membership when the requested tenant is unavailable.
- **Scenario (verified in source)** — In a fixture with one user entitled in two organizations, render an agent plan or draft form for the first organization, change the selected organization, and submit the old form. Repeat with membership in the original organization revoked. Cover run creation from an API client holding old context.
- **Expected** — The server validates the organization the caller confirmed against live membership and effective policy. A stale or revoked context fails without writes, audit changes, or queued work in either organization.
- **Required fix** — Bind mutations to explicit organization intent. Bind the plan confirmation to organization and validated input, and reject context mismatches before executing. Retain per-tenant idempotency and prevent silent fallback on writes.
- **Regression tests** — Two-tab stale form, revoked membership with another valid membership, stale API context, and successful same-tenant submission and retry. Assert database and queue effects in both tenants.

### P1-2 — Incomplete tenant write and relationship enforcement

- **Affected** — `apps/tenancy/models.py:50–83`, `apps/design/models.py:40–50`, `apps/design/services.py:78–97`.
- **Root cause** — The manager filters its queryset and instance `save()` checks ownership. Bulk writes skip those instance checks, and update paths can reassign organization ownership. Theme restore trusts its version instance while the live-theme relationship lacks a same-tenant constraint.
- **Scenario (verified in source)** — Exercise bulk create, queryset update, and bulk update in fixtures with two organizations. Attempt to restore a published version from the second tenant through the first tenant's service context.
- **Expected** — Tenant-owned records stay in their original organization. Same-tenant relationships are enforced for all supported write paths.
- **Required fix** — Guard supported bulk operations, prevent organization reassignment, and reserve unrestricted managers for explicit platform operations. Re-fetch restore targets through the scoped manager and enforce same-tenant references at the service and data boundaries.
- **Regression tests** — Verify rejection of cross-tenant bulk creation, bulk and queryset reassignment, and cross-tenant restore. Verify valid bulk writes and valid restore still work. Verify behavior without an active tenant.

### P1-3 — Approval does not identify the preview shown

- **Affected** — `templates/agents/_run.html:16–19`, `apps/agents/api.py:60–63,179–195`, `apps/agents/runtime.py:245–266,288–302`. The gap is documented at `docs/modules/M01_FOUNDATION.md:67`.
- **Root cause** — Decisions identify a step by position. Retry can reopen that position with a fresh preview. The row lock serializes the decision but does not distinguish approval revisions.
- **Scenario (verified in source)** — Keep a review page open for an approval. Through the normal workflow, approve the step, let the action fail, and retry so a fresh preview appears. Submit a decision from the older page or API payload while the refreshed preview is pending.
- **Expected** — The decision applies only to the exact preview the reviewer saw. A stale request conflicts and leaves the new approval pending.
- **Required fix** — Persist a preview revision or digest and submit it in both web and API decisions. Verify it under the run lock before recording the decision, enqueuing, or applying the action.
- **Regression tests** — Stale approve and stale reject both conflict after retry, with no audit decision, queue publication, or side effect. A valid decision for the latest preview succeeds once under concurrent submission.

### P1-4 — Privileged diagnostics are visible through agent results

- **Affected** — `apps/core/actions.py:29–43,56–65`, `apps/access/catalogue.py:59–74`, `apps/agents/api.py:16–36,125–138,161–176`, `apps/shell/views.py:559–586`.
- **Root cause** — Running diagnostics requires `DIAGNOSTICS`. The shell and API authorize viewing a run under `AGENTS_VIEW` and expose its nested step results without checking the result's access policy. Tenant owners and admins also receive the detailed shared diagnostics permission.
- **Scenario (verified in source)** — In a single entitled test organization, have an authorized account run Platform Sentinel and compare the resulting shell evidence, API detail, and API list under a manager account without diagnostics permission.
- **Expected** — The viewer's effective permissions govern returned step data. Detailed shared infrastructure results are available only to authorized platform operators.
- **Required fix** — Apply consistent per-result authorization across shell and API list/detail serializers. Separate operator diagnostics from sanitized tenant status.
- **Regression tests** — Assert that a manager cannot receive privileged result fields through any run response and that authorized operators can read them. Retain cross-tenant denial tests and ordinary run visibility where permitted.

### P1-5 — Offline cache persists session-rendered HTML

- **Affected** — `templates/shell/sw.js:2–12`, `apps/shell/views.py:74–89`, `templates/base.html:12–20`, `tests/e2e/shell.spec.ts:85–98`.
- **Root cause** — The authenticated service-worker precache can store the server-rendered offline response. Its shared base can include a tenant theme key, CSRF token, and queued flash messages. The current test checks cache URL membership rather than response content.
- **Scenario (verified in source)** — In a fresh Chrome context, register the service worker while signed in with a custom theme and a flash message. Validate the cached offline response before and after logout and after changing tenant or account.
- **Expected** — The offline fallback is the same public, session-independent response throughout. Cache Storage retains no tenant identifier, session-specific token, or private notification.
- **Required fix** — Use a public fallback that renders without session context. Precache it without credentials and retire older caches that may contain personalized HTML.
- **Regression tests** — Assert against cached body content in authenticated and anonymous install flows, after logout and account switching, and during offline navigation. Verify older cache versions are removed.

### P1-6 — Contextual delegation uses stale values and loses focus

- **Affected** — `templates/shell/design_studio.html:5–16`, `templates/agents/_delegate.html:2–16`, `templates/agents/_plan.html:2–9`, `frontend/app.js:120–131`, `templates/app.html:81–89`, `templates/base.html:17–20`.
- **Root cause** — The delegate launcher embeds initial page values. Changing the editor updates the contrast fragment and leaves the launcher unchanged. The drawer swap handler sets focus only when first opening, and transport errors go to a toast outside the modal.
- **Scenario (browser reproduced on the earlier branch; source unchanged)** — At 1440 px and 390 px, set the editor to `#334488` and Compact. Delegate this opened with `#A38F48` and Comfortable. Pressing Enter on See the plan left focus on `body`. Error placement was verified in source.
- **Expected** — The drawer receives current editor values. Every step establishes meaningful focus, failures are visible and announced in the dialog, and closing restores focus to the launcher.
- **Required fix** — Submit the live inputs instead of initial query values. Give each modal step a usable accessible name, focus its heading or first invalid field after swaps, render errors in the dialog, and restore launcher focus on close.
- **Regression tests** — Run the complete keyboard-only studio-to-plan path at desktop and mobile widths. Verify editor values, forward and back focus, field validation, transport error announcement, and focus restoration.

## P2 — Remaining race conditions and follow-up

### P2-1 — Dispatch bookkeeping can cross queue transitions

- **Affected** — `apps/agents/dispatch.py:27–47,50–68`, `apps/agents/runtime.py:39–45,245–265,288–302`.
- **Root cause** — Publish success or failure updates metadata by run primary key only. Approval or retry can reset the same row for a new dispatch while an older publisher is still writing its outcome.
- **Scenario (verified in source)** — In a deterministic concurrency fixture, hold the old publication's metadata update, requeue the run, and arrange a new publication with a different outcome. Release the old update last.
- **Expected** — Only the current handoff changes current dispatch metadata. A failed current publication stays eligible after the short grace period instead of being assigned the six-minute stale-message threshold by an older success.
- **Required fix** — Store a dispatch generation or separate outbox row per queue transition. Make both metadata updates conditional on the generation that was published.
- **Regression tests** — Exercise old-success/new-failure and old-failure/new-success orderings with deterministic synchronization. Assert prompt sweep recovery, accurate counters, and one committed effect across duplicate deliveries.

### P2-2 — Production Redis limiter has an expiry race

- **Affected** — `apps/identity/forms.py:20–36`, `config/settings/test.py:3–7`, `tests/test_concurrency.py:136–146`, `tests/test_reliability.py:287–305`.
- **Root cause** — The pinned Django Redis backend checks existence separately from incrementing. Expiry between commands can create a counter with no TTL. The fallback can overwrite attempts another request counted in a fresh window. Current pytest settings use local-memory cache.
- **Scenario (verified against source and the pinned backend; no real-Redis expiry test was executed)** — Exercise a fixed-window rollover under concurrent admin and app sign-in attempts using a short test TTL and controlled synchronization around the window boundary.
- **Expected** — Every created counter has an expiry; attempts in a new window are retained, and the next valid login succeeds after the window.
- **Required fix** — Use one atomic Redis increment-and-initialize-expiry operation. Preserve the shared app/admin limit and define how successful sign-in interacts with concurrent or expired windows.
- **Regression tests** — Run against real Redis in CI. Verify expiry-boundary concurrency, shared counters, bounded password validation attempts, positive TTL, and normal sign-in after the new window expires. Keep the existing fast local-cache tests.

### P2-3 — Public readiness exposes shared backlog presence

- **Affected** — `apps/agents/apps.py:7–23`, `apps/shell/views.py:43–54,362–370`.
- **Root cause** — A global pending-run query feeds the shared health registry. Public readiness publishes the check by name and tenant diagnostics use the same registry.
- **Scenario (verified in source)** — With two fixture tenants, leave only one tenant's run pending beyond the dispatch grace period and compare anonymous readiness, the other tenant's diagnostics, and operator telemetry.
- **Expected** — Public readiness reports operational probe state. Tenant diagnostics expose only properly scoped information. Operators retain backlog visibility.
- **Required fix** — Move fleet backlog detection to operator-only telemetry. Where tenant status is needed, scope its query to the authorized organization.
- **Regression tests** — Change backlog in tenant A and verify that the public response and tenant B's output do not reveal it. Verify the operator view still reflects the change.

### P2-4 — Command palette treats locked routes as available

- **Affected** — `apps/shell/views.py:159–195`, `templates/shell/_command.html:2–6`, `apps/shell/views.py:477–491,619–623`.
- **Root cause** — Search filters shortcuts by role alone and drops the entitlement state of catalogue results.
- **Scenario (verified in source)** — Search for Agents or Approvals as an Evolve owner or in an Evolve preview. Search for a catalogue item with a lock and compare the result with sidebar navigation.
- **Expected** — Discoverable plan locks are labeled and link to an accessible explanation. Unavailable operational shortcuts and denied-role content are omitted as appropriate. Direct requests remain server-enforced.
- **Required fix** — Use the common access and entitlement decision for palette results and preserve lock state in the result model.
- **Regression tests** — Exercise included, locked, preview, and role-denied states by keyboard on desktop and mobile. Verify the lock drawer and absence of unauthorized result data.

### P2-5 — Home loads unbounded agent history

- **Affected** — `apps/shell/views.py:130–153`, `templates/shell/home.html:10–33`.
- **Root cause** — Boolean evaluation of `runs` materializes the full queryset before filtering or slicing. Role permission triggers the query even when the template hides agent panels under a plan lock.
- **Scenario (verified in source)** — Load Home with a large tenant run history under an entitlement that includes Agents, then under a plan lock. Capture SQL and returned row counts.
- **Expected** — Home queries bounded recent and waiting slices only when the corresponding panels are authorized.
- **Required fix** — Gate the queries by effective entitlement and use explicit conditions that avoid queryset truthiness. Apply database limits before evaluation.
- **Regression tests** — Assert SQL limits and correct results with large history. Assert that Home does not load run history under a plan lock or without permission.

### P2-6 — Inventory sorting loses state and has invisible focus stops

- **Affected** — `frontend/app.css:130–141`, `templates/shell/_inventory_grid.html:3–7`, `templates/shell/inventory.html:6–14`, `apps/shell/views.py:287–298`.
- **Root cause** — The mobile layout visually clips the table header but leaves its links focusable. Desktop HTMX sorts replace the grid alone, while the separate filter form retains old hidden sort values.
- **Scenario (verified in source)** — Tab through mobile inventory controls. On desktop choose a different sort, then change the search or area filter.
- **Expected** — All keyboard-focusable controls are visible, and sort order survives filtering and history navigation.
- **Required fix** — Supply labeled, visible sorting controls at all widths and synchronize the sort, filter, and URL state in each update.
- **Regression tests** — Verify visible mobile tab stops, keyboard sorting, retained sort direction through filters, and browser back/forward behavior.

### P2-7 — Invalid theme preview can report a passing color

- **Affected** — `apps/shell/views.py:397–420`, `templates/shell/design_studio.html:11–16`, `templates/shell/_contrast.html:2–5`.
- **Root cause** — The view queues a flash on invalid input and substitutes the default accent audit. The HTMX response contains only the contrast fragment, so it can show a valid result for a different color while leaving the invalid value in the editor.
- **Scenario (verified in source)** — Enter an incomplete hex color such as `#123` and trigger the contrast preview update without submitting the draft.
- **Expected** — The preview identifies the invalid input, associates its error with the field, and does not report a passing audit.
- **Required fix** — Render localized field validation in the HTMX fragment, preserve the entered value, and suppress the sample and pass state until input is valid.
- **Regression tests** — Exercise invalid and corrected values through HTMX and full-page entry points. Assert the error is visible and announced, and passing results appear only for valid input.

## Verified fixes, test evidence, and CI gaps

- **Dispatch and correlation** — At `4d73bab`, one initial publish failure was simulated. The actual Redis 8.12.2 broker, Celery scheduler, and worker recovered and completed the run. All nine audit events carried the expected delegation or approval request ID. This is a simulated failure with real recovery, not a live broker-outage test.
- **Approval concurrency** — The tenant-scoped joined read and MySQL concurrent decision test passed. The write-side revision issue remains P1-3.
- **Flag audit atomicity** — Injected audit failures rolled back flag changes. Six concurrent MySQL mutations produced a consistent before-and-after audit history.
- **Admin authentication** — Shared counter, route parity, reset, non-staff denial, and parallel-attempt checks passed with local-memory cache. Production Redis coverage remains P2-2.
- **Local suites at `4d73bab`** — MySQL 8.4.7: **136 passed in 7.58 s**. SQLite: **130 passed, 6 MySQL-only tests skipped**. Chrome with MySQL, Redis, worker, and beat: **116 passed in 1.5 min** across desktop, tablet and mobile. The desktop agent publish/rollback journey passed. Frontend build, Ruff lint and format, Django checks, migration drift, translations, catalogue, OpenAPI validation, and patch whitespace check passed. The new migration preserved all three runs in a previous-candidate SQLite copy.
- **Exact-tip hosted CI** — GitHub reported PR workflow run **51935208878** completed successfully for `3b3a576`. This was observed, not triggered by this review. `.github/workflows/ci.yml:3–12,30–62` now enables PR runs, starts worker and scheduler, waits for readiness, and checks migration drift. The hosted workflow does not assert Redis limiter semantics because pytest still forces local-memory cache. Its browser job uses development settings and the active approval journey is desktop-only (`playwright.config.ts:12–16`). Add the regression coverage above to the final candidate's hosted CI.
- **Boundaries** — Database row locks and transaction boundaries protect current database-only mutations. No external mutating provider action was identified in the registered M01 tools. A future external mutation needs a transactional outbox and an idempotent consumer before registration (`apps/agents/registry.py:63–73`). Shared notifications, files, comments, and production data/document engines remain M07 work. The P1 findings are in M01's existing paths.
- **Evidence limits** — All six P1s and all listed P2s were reconstructed and checked against the current source. Only P1-6 has earlier direct browser reproduction, and the source-based failure scenarios are labeled above. The earlier intermittent command-palette abort was not reproduced in the subsequent 116-pass browser run and is not included as a verified remaining defect. Exact hosted step counts and production-settings behavior were not independently rerun for this handoff.

## Exact conditions for READY TO MERGE

1. Close all six P1 findings and add the specified regressions.
2. Close both P2 race conditions with deterministic dispatch tests and real Redis expiry/concurrency coverage. Record a disposition for every other P2.
3. Obtain green hosted CI on the final candidate with MySQL, real Redis limiter tests, Celery worker and scheduler, and desktop/tablet/mobile Chrome. Verify the active keyboard delegation flow at desktop and mobile widths. Verify that recovered work retains request IDs and applies its database effects once.
