import pytest

from apps.access.catalogue import Plan, Role
from apps.agents import registry, runtime
from apps.agents.models import AgentRun
from apps.core import flags
from apps.core.errors import AccessDenied, ConflictError, DomainError, FeatureLocked
from apps.core.models import AuditEvent
from apps.design import services
from apps.design.models import ThemeVersion
from apps.tenancy.context import tenant_context
from apps.tenancy.models import Membership
from tests.conftest import preview_of

GOAL = "design.refresh_brand"
PALE = {"accent": "#FFE070", "density": "compact"}


@pytest.fixture
def start(tenant, django_capture_on_commit_callbacks):
    def _start(user=None, data=None, key="key-1", goal=GOAL):
        with django_capture_on_commit_callbacks(execute=True):
            run, _ = runtime.start(tenant.access(user or tenant.manager), goal, data or PALE, key)
        run.refresh_from_db()
        return run

    return _start


@pytest.fixture
def decide(tenant, django_capture_on_commit_callbacks):
    def _decide(run, approve=True, user=None, before=None):
        with django_capture_on_commit_callbacks(execute=True):
            runtime.decide(
                tenant.access(user or tenant.owner), run, 2, preview_of(run), approve=approve
            )
            if before:
                before()
        run.refresh_from_db()
        return run

    return _decide


def test_full_journey_with_human_approval(tenant, start, decide):
    run = start()
    assert run.status == "awaiting_approval"
    assert services.live_version(tenant.org) is None  # Nothing is live before approval.
    draft = ThemeVersion.objects.get()
    assert draft.accent != PALE["accent"]  # Weak colour was corrected first.
    assert (draft.agent_key, draft.created_by) == ("brand-steward", tenant.manager)
    assert run.steps.get(position=2).preview[0]["after"] == draft.accent

    run = decide(run)
    assert run.status == "completed"
    assert services.live_version(tenant.org) == draft
    actions = AuditEvent.objects.filter(target_id=str(run.public_id)).order_by("id")
    assert [(e.actor_kind, e.action.split(".", 1)[1]) for e in actions] == [
        ("human", "run.delegated"),
        ("agent", "step.succeeded"),
        ("agent", "step.succeeded"),
        ("agent", "approval.requested"),
        ("human", "approval.approved"),
        ("agent", "step.succeeded"),
        ("agent", "run.completed"),
    ]


def test_rejection_changes_nothing_live(tenant, start, decide):
    run = decide(start(), approve=False)
    assert run.status == "partial"  # The draft exists, so this is not a clean cancel.
    assert services.live_version(tenant.org) is None
    with pytest.raises(ConflictError):
        runtime.decide(tenant.access(tenant.owner), run, 2, preview_of(run), approve=True)


def test_delegator_without_approval_right_cannot_approve(tenant, start):
    run = start()
    with pytest.raises(AccessDenied):
        runtime.decide(tenant.access(tenant.manager), run, 2, preview_of(run), approve=True)


def test_delegator_losing_access_stops_the_run(tenant, start, decide):
    run = start()
    Membership.objects.filter(user=tenant.manager).update(is_active=False)
    run = decide(run)
    assert run.status == "partial"
    assert services.live_version(tenant.org) is None


def test_approver_demoted_before_execution_stops_the_run(tenant, start, decide):
    def demote():
        Membership.objects.filter(user=tenant.owner).update(role=Role.MEMBER)

    run = decide(start(), before=demote)
    assert run.steps.get(position=2).status == "failed"
    assert services.live_version(tenant.org) is None


def test_plan_downgrade_stops_the_run(tenant, start, decide):
    def downgrade():
        type(tenant.org).objects.filter(pk=tenant.org.pk).update(plan=Plan.EVOLVE)

    run = decide(start(), before=downgrade)
    assert run.status == "partial"
    assert services.live_version(tenant.org) is None


def test_kill_switch_blocks_start_and_approval(tenant, start):
    run = start()
    flags.set_flag(registry.Actor(tenant.access(tenant.owner)), "agents.execution", False)
    with pytest.raises(ConflictError):
        runtime.decide(tenant.access(tenant.owner), run, 2, preview_of(run), approve=True)
    with pytest.raises(ConflictError):
        runtime.start(tenant.access(tenant.manager), GOAL, PALE, "key-2")


def test_stale_draft_conflicts_then_retry_needs_new_approval(tenant, start, decide):
    run = start()
    actor = registry.Actor(tenant.access(tenant.owner))
    services.publish(actor, services.create_draft(actor, accent="#2F7D6B"))
    run = decide(run)
    assert run.steps.get(position=2).status == "failed"
    assert services.live_version(tenant.org).accent == "#2F7D6B"
    assert run.can_retry
    runtime.retry(tenant.access(tenant.manager), run)
    runtime.advance(run.pk)
    run.refresh_from_db()
    assert run.status == "awaiting_approval"
    assert run.steps.get(position=2).decided_by is None


def test_idempotency(tenant, start):
    first = start()
    again, created = runtime.start(tenant.access(tenant.manager), GOAL, PALE, "key-1")
    assert (again, created) == (first, False)
    runtime.advance(first.pk)  # A duplicate queue delivery.
    assert ThemeVersion.objects.count() == 1
    with pytest.raises(ConflictError):
        runtime.start(tenant.access(tenant.manager), GOAL, {"accent": "#000000"}, "key-1")
    with pytest.raises(ConflictError):
        runtime.start(tenant.access(tenant.owner), GOAL, PALE, "key-1")


def test_crashing_step_rolls_back_and_hides_details(tenant, start, monkeypatch):
    action = registry.ACTIONS["design.theme.draft"]

    def crash(actor, data):
        services.create_draft(actor, **data)
        raise RuntimeError("secret connection string")

    monkeypatch.setitem(
        registry.ACTIONS, action.key, type(action)(**{**vars(action), "handler": crash})
    )
    run = start()
    assert run.status == "failed"
    assert "secret" not in run.error
    assert ThemeVersion.objects.count() == 0
    assert run.steps.get(position=2).status == "skipped"


def test_agent_cannot_use_tools_outside_its_allowlist(tenant, start, monkeypatch):
    goal = registry.GOALS[GOAL]

    def rogue(data):
        return [registry.PlannedStep("platform.flag.set", {"flag": "x", "enabled": False})]

    monkeypatch.setitem(registry.GOALS, GOAL, type(goal)(**{**vars(goal), "planner": rogue}))
    with pytest.raises(AccessDenied):
        start()


def test_stored_step_is_rechecked_against_allowlist(tenant, start):
    run = start()
    run.steps.filter(position=2).update(action_key="platform.flag.set", status="pending")
    AgentRun.objects.filter(pk=run.pk).update(status="queued")
    runtime.advance(run.pk)
    run.refresh_from_db()
    assert run.steps.get(position=2).status == "failed"


def test_delegation_rules(tenant, start):
    with pytest.raises(AccessDenied):
        start(user=tenant.member)
    with pytest.raises(AccessDenied):  # Diagnostics needs a right managers lack.
        start(goal="platform.health_review", data={})
    with pytest.raises(DomainError):
        start(data={"accent": "red"})
    tenant.org.plan = Plan.EVOLVE
    tenant.org.save()
    with pytest.raises(FeatureLocked):
        start()


def test_read_only_agent_finishes_without_approval(tenant, start):
    run = start(user=tenant.owner, goal="platform.health_review", data={"x": 1})
    assert run.status == "completed"
    assert run.steps.get().result["passed"] is True


def test_cancel_rules(tenant, start):
    run = start(user=tenant.owner)
    with pytest.raises(AccessDenied):  # Not their run, and not an approver.
        runtime.cancel(tenant.access(tenant.manager), run)
    runtime.cancel(tenant.access(tenant.owner), run)
    run.refresh_from_db()
    assert run.status == "partial"
    with pytest.raises(ConflictError):
        runtime.cancel(tenant.access(tenant.owner), run)


def test_stalled_runs_are_requeued(tenant, start):
    from datetime import timedelta

    from django.utils import timezone

    from apps.agents.tasks import resume_stalled_runs

    run, _ = runtime.start(tenant.access(tenant.manager), GOAL, PALE, "lost-message")
    assert run.status == "queued"
    long_ago = timezone.now() - timedelta(hours=1)
    AgentRun.objects.filter(pk=run.pk).update(updated_at=long_ago, dispatched_at=long_ago)
    resume_stalled_runs()
    run.refresh_from_db()
    assert run.status == "awaiting_approval"


def test_every_tool_and_goal_is_well_formed():
    for agent in registry.AGENTS.values():
        assert set(agent.tools) <= set(registry.ACTIONS)
    for goal in registry.GOALS.values():
        assert goal.agent in registry.AGENTS
    for action in registry.ACTIONS.values():
        assert not action.needs_approval or action.preview


class TestApi:
    def post(self, client, url, body, **headers):
        return client.post(url, body, content_type="application/json", headers=headers)

    def test_journey_isolation_and_errors(self, world, django_capture_on_commit_callbacks):
        manager, owner = world.client(world.manager), world.client(world.owner)
        body = {"goal": GOAL, "input": PALE}
        missing = self.post(manager, "/api/v1/runs", body)
        assert missing.status_code == 400
        with django_capture_on_commit_callbacks(execute=True):
            created = self.post(manager, "/api/v1/runs", body, idempotency_key="api-1")
        assert created.status_code == 201
        assert self.post(manager, "/api/v1/runs", body, idempotency_key="api-1").status_code == 200
        url = f"/api/v1/runs/{created.json()['id']}"
        assert manager.get(url).json()["status"] == "awaiting_approval"

        outsider = world.client(world.outsider)
        assert outsider.get(url).status_code == 404
        assert outsider.get("/api/v1/runs").json()["count"] == 0
        assert outsider.get(f"/agents/runs/{created.json()['id']}/").status_code == 404
        preview_id = manager.get(url).json()["steps"][2]["preview_id"]
        decision = {"step": 2, "approve": True, "preview_id": preview_id}
        assert self.post(outsider, f"{url}/decision", decision).status_code == 404
        assert self.post(manager, f"{url}/decision", decision).status_code == 403
        assert (
            self.post(owner, f"{url}/decision", {"step": -1}).json()["error"]["code"] == "invalid"
        )
        with django_capture_on_commit_callbacks(execute=True):
            assert self.post(owner, f"{url}/decision", decision).status_code == 200
        assert owner.get(url).json()["status"] == "completed"
        assert self.post(owner, f"{url}/decision", decision).status_code == 409
        with tenant_context(world.other):
            assert services.live_version(world.other) is None

    def test_capabilities_and_schema(self, world):
        client = world.client(world.owner)
        actions = {a["key"]: a for a in client.get("/api/v1/capabilities").json()["actions"]}
        assert actions["design.theme.publish"]["requires_approval"] is True
        assert client.get("/api/v1/schema").status_code == 200
