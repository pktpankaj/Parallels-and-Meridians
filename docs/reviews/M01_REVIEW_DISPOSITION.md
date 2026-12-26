# M01 re-review: what was done

Answers each finding in [M01_CODEX_REREVIEW.md](M01_CODEX_REREVIEW.md). Every finding was reproduced on `3b3a576` before it was changed. **Not independently verified yet.**

Server tests are in `tests/test_review.py` unless another file is named. Browser tests are in `tests/e2e/review.spec.ts` (desktop and phone) and `tests/e2e/shell.spec.ts` (all three sizes).

## P1

| Finding | Reproduced as | Fix | Tests |
|---|---|---|---|
| P1-1 Tenant intent | A form opened for one organization created a run in another | `apps/access/intent.py`: every change names its organization, or is refused. Plans are signed for person, organization, goal and input | `TestTenantIntent` |
| P1-2 Tenant writes | Bulk create, update and restore crossed organizations | `apps/tenancy/models.py`: guarded bulk operations, no ownership change, checked links. Themes are re-read through the scoped manager | `TestTenantWrites` |
| P1-3 Preview identity | An old page approved a new preview | `preview_id` per preview, checked under the run lock | `TestPreviewIdentity`, `test_old_and_current_decisions_race` (MySQL) |
| P1-4 Diagnostics in results | A manager read the database version | `apps/agents/visibility.py` for page, API detail and list. Details are for operators only | `TestDiagnosticsVisibility` |
| P1-5 Offline cache | Stored page held an organization ID, CSRF token and message | Page rendered without the request, fetched without cookies, older caches removed | `test_offline_page_is_identical_for_everyone`, "the offline page is public" |
| P1-6 Contextual delegation | Drawer opened with other values, focus was lost | Live inputs, focus on heading or first invalid field, errors inside the dialog | "delegation from the studio" |

## P2

| Finding | Disposition | Tests |
|---|---|---|
| P2-1 Dispatch bookkeeping race | **Fixed.** `dispatch_generation` per hand-over, both updates conditional on it | `test_late_publisher_cannot_describe_the_next_hand_over`, both orders |
| P2-2 Limiter expiry race | **Fixed.** One atomic Redis step in `apps/core/limits.py` | `tests/test_limits.py` and `test_parallel_guesses_on_redis_share_one_limit` on real Redis. In CI they fail instead of being skipped |
| P2-3 Backlog in readiness | **Fixed.** Operator checks are separate from probes | `test_backlog_is_for_operators_only` |
| P2-4 Palette and locks | **Fixed.** Same access decision as the navigation, locks labelled | `test_palette_uses_the_navigation_decision`, "command palette labels" |
| P2-5 Unbounded Home query | **Fixed.** Limited, and skipped without the right or the plan | `test_home_reads_a_bounded_slice_only_when_allowed` |
| P2-6 Inventory sorting | **Fixed.** Visible sort controls at every width, kept in step with the address | "inventory grid" |
| P2-7 Invalid colour preview | **Fixed.** Error tied to the field, no verdict until valid | `test_invalid_preview_gives_no_verdict`, "contrast preview" |

## Decisions to check

- **Operator** means Django staff status until M04 defines a role.
- **Owners and administrators** no longer see versions, error details or timings.
- **API change:** `X-Organization` is required on every change, and decisions need `preview_id`.
- **Access preview** and organization switching are session settings, not organization data, so they do not carry the organization field.
- **Same-organization links** are enforced in the model layer, not by a database constraint. Raw SQL and internal Django APIs bypass it.

## Open

- **Inventory, Back then Forward:** in one full local run, going Forward straight after Back left the area filter empty. It passed in 53 repeats and did not reproduce with a slowed page script. Cause unknown. The test now waits for the page to finish loading before it goes Forward.
- **CI readiness:** the first hosted run (`2b06dfb`) timed out waiting for `/readyz`. Later runs passed and the cause was not found. CI now reports the failing check.
