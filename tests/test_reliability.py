"""Regression tests for the independent review of M01."""

from datetime import timedelta
from unittest import mock

import pytest
from django.core.cache import cache
from django.db import connection
from django.db.models import query
from django.utils import timezone
from kombu.exceptions import OperationalError

from apps.agents import dispatch, runtime
from apps.agents.models import AgentRun, AgentStep
from apps.agents.registry import Actor
from apps.agents.tasks import advance_run, resume_stalled_runs
from apps.core import flags, health
from apps.core.context import request_id_var
from apps.core.models import AuditEvent, FlagOverride
from apps.design.models import ThemeVersion
from apps.tenancy.context import tenant_context

GOAL, DATA = "design.refresh_brand", {"accent": "#2F7D6B"}
FORM = {"goal": GOAL, "accent": "#2F7D6B", "density": "compact", "request_key": "web-1"}


@pytest.fixture
def broker_down():
    with mock.patch.object(advance_run, "delay", side_effect=OperationalError("refused")) as down:
        yield down


def age(run, **delta):
    then = timezone.now() - timedelta(**delta)
    AgentRun.all_tenants.filter(pk=run.pk).update(updated_at=then)


@pytest.fixture
def waiting_run(tenant):
    """A run paused for approval, driven without the queue."""
    run, _ = runtime.start(tenant.access(tenant.manager), GOAL, DATA, "waiting")
    runtime.advance(run.pk)
    run.refresh_from_db()
    assert run.status == "awaiting_approval"
    return run


class TestDispatch:
    @pytest.mark.django_db(transaction=True)
    def test_broker_failure_keeps_the_work_and_recovers(self, world):
        client = world.client(world.manager)
        with mock.patch.object(advance_run, "delay", side_effect=OperationalError("refused")):
            response = client.post("/agents/runs/", FORM, headers={"X-Request-ID": "origin-0001"})
            assert response.status_code == 302  # The person is not shown a server error.
            page = client.get(response["Location"]).content.decode()
            assert "will start by itself" in page
            run = AgentRun.all_tenants.get()
            assert (run.status, run.dispatched_at) == ("queued", None)
            assert (run.dispatch_attempts, run.dispatch_error) == (1, "OperationalError")
            age(run, seconds=30)
            resume_stalled_runs()  # Still down: nothing is lost and nothing raises.
            run.refresh_from_db()
            assert (run.status, run.dispatch_attempts) == ("queued", 2)
            assert health.CHECKS["agent_runs"]()[0] == health.WARN
        resume_stalled_runs()
        run.refresh_from_db()
        assert run.status == "awaiting_approval"
        assert run.dispatched_at and not run.dispatch_error
        assert health.CHECKS["agent_runs"]()[0] == health.OK
        # Work replayed by the scheduler still belongs to the request that asked for it.
        assert set(AuditEvent.objects.values_list("request_id", flat=True)) == {"origin-0001"}

    @pytest.mark.django_db(transaction=True)
    def test_broker_failure_during_approval_recovers(self, world):
        with tenant_context(world.org):
            run, _ = runtime.start(world.access(world.manager), GOAL, DATA, "k")
        url = f"/agents/runs/{run.public_id}"
        with mock.patch.object(advance_run, "delay", side_effect=OperationalError("refused")):
            response = world.client(world.owner).post(f"{url}/approve/", {"step": "2"})
        assert response.status_code == 302
        run.refresh_from_db()
        assert run.status == "queued"
        age(run, seconds=30)
        resume_stalled_runs()
        run.refresh_from_db()
        assert run.status == "completed"

    def test_replayed_messages_apply_once(self, tenant):
        run, _ = runtime.start(tenant.access(tenant.manager), GOAL, DATA, "k")
        for _delivery in range(3):
            advance_run(run.pk, tenant.org.pk)
        assert ThemeVersion.objects.count() == 1
        assert AuditEvent.objects.filter(action="agents.approval.requested").count() == 1

    def test_sweep_leaves_fresh_paused_and_finished_runs(self, tenant, waiting_run):
        run, _ = runtime.start(tenant.access(tenant.manager), GOAL, DATA, "fresh")
        age(waiting_run, hours=1)
        assert not dispatch.waiting().exists()
        AgentRun.objects.filter(pk=run.pk).update(dispatched_at=timezone.now())
        age(run, hours=1)  # Published just now, so it gets time before a second attempt.
        assert not dispatch.waiting().exists()

    def test_sweep_stops_at_first_failure(self, tenant, broker_down):
        for key in ("a", "b", "c"):
            age(runtime.start(tenant.access(tenant.manager), GOAL, DATA, key)[0], seconds=30)
        assert dispatch.sweep() == 0
        assert broker_down.call_count == 1

    def test_sweep_keeps_each_run_in_its_own_organization(self, world):
        for org, user in ((world.org, world.owner), (world.other, world.outsider)):
            with tenant_context(org):
                run, _ = runtime.start(world.access(user, org), GOAL, DATA, "same-key")
                age(run, seconds=30)
        assert dispatch.sweep() == 2
        for org in (world.org, world.other):
            with tenant_context(org):
                assert AgentRun.objects.get().status == "awaiting_approval"
                assert ThemeVersion.objects.count() == 1


class TestReadiness:
    @pytest.fixture(autouse=True)
    def _queued(self, settings, monkeypatch):
        settings.CELERY_TASK_ALWAYS_EAGER = False
        monkeypatch.setitem(health.CHECKS, "task_queue", lambda: (health.OK, ""))

    @pytest.mark.parametrize("missing", ["worker", "scheduler"])
    def test_needs_worker_and_scheduler(self, client, db, missing):
        health.beat("worker")
        health.beat("scheduler")
        assert client.get("/readyz").status_code == 200
        cache.delete(f"heartbeat:{missing}")
        response = client.get("/readyz")
        assert response.status_code == 503
        assert response.json()["checks"][missing] == "failed"
        assert client.get("/healthz").status_code == 200

    def test_old_heartbeat_fails(self, client, db):
        health.beat("worker")
        health.beat("scheduler")
        cache.set("heartbeat:worker", cache.get("heartbeat:worker") - 120)
        assert client.get("/readyz").json()["checks"]["worker"] == "failed"

    def test_scheduled_task_name_is_real(self, settings):
        entries = settings.CELERY_BEAT_SCHEDULE.values()
        assert health.SCHEDULED_TASK in {entry["task"] for entry in entries}
        assert resume_stalled_runs.name == health.SCHEDULED_TASK


def test_background_events_follow_the_request_that_caused_them(world):
    def call(user, url, body, request_id):
        response = world.client(user).post(url, body, headers={"X-Request-ID": request_id})
        assert response.status_code == 302

    call(world.manager, "/agents/runs/", FORM, "delegate-01")
    run = AgentRun.all_tenants.get()
    advance_run(run.pk, world.org.pk)
    call(world.owner, f"/agents/runs/{run.public_id}/approve/", {"step": 2}, "approve-01")
    advance_run(run.pk, world.org.pk)
    events = AuditEvent.objects.order_by("id").values_list("action", "request_id")
    split = [action for action, _ in events].index("agents.approval.approved")
    assert {request_id for _, request_id in events[:split]} == {"delegate-01"}
    assert {request_id for _, request_id in events[split:]} == {"approve-01"}
    assert ("agents.run.completed", "approve-01") in events
    assert ("design.theme.published", "approve-01") in events
    assert request_id_var.get() == ""  # Nothing leaks into the next task.


def test_error_response_logs_keep_the_request_id(client, db):
    import logging

    from apps.core.logging import RequestIdFilter

    seen = []
    handler = logging.Handler()
    handler.addFilter(RequestIdFilter())
    handler.emit = lambda record: seen.append(record.request_id)
    logger = logging.getLogger("django.request")
    logger.addHandler(handler)
    try:
        client.get("/missing/", headers={"X-Request-ID": "missing-0001"})
    finally:
        logger.removeHandler(handler)
    assert seen == ["missing-0001"]


def test_request_id_travels_with_any_queued_task():
    """The shared mechanism for tasks in later modules, which have no run row to read from."""
    from types import SimpleNamespace

    from apps.core import celery_signals as signals

    headers = {}
    token = request_id_var.set("origin-0002")
    signals.send_request_id(headers=headers)
    request_id_var.reset(token)
    assert headers == {"request_id": "origin-0002"}

    signals.restore_request_id("task-1", SimpleNamespace(request=SimpleNamespace(**headers)))
    assert request_id_var.get() == "origin-0002"
    signals.clear_request_id("task-1")
    assert request_id_var.get() == ""


class TestConsistentReads:
    def test_decision_during_page_load(self, world, waiting_run):
        """The reported failure: a decision committed between reading runs and their steps."""
        original = query.prefetch_related_objects

        def decide_first(*args, **kwargs):
            AgentStep.objects.filter(run=waiting_run, position=2).update(status="approved")
            return original(*args, **kwargs)

        with mock.patch.object(query, "prefetch_related_objects", decide_first):
            assert world.client(world.owner).get("/approvals/").status_code == 200

    def test_run_without_matching_step_is_simply_absent(self, world, waiting_run):
        AgentStep.objects.filter(run=waiting_run, position=2).update(status="approved")
        response = world.client(world.owner).get("/approvals/")
        assert response.status_code == 200
        assert response.context["rows"] == []

    @pytest.mark.parametrize("kind", ["page", "api", "list"])
    def test_run_and_steps_come_from_one_statement(self, world, waiting_run, kind):
        from django.test.utils import CaptureQueriesContext

        url = {
            "page": f"/agents/runs/{waiting_run.public_id}/",
            "api": f"/api/v1/runs/{waiting_run.public_id}",
            "list": "/api/v1/runs",
        }[kind]
        client = world.client(world.owner)
        with CaptureQueriesContext(connection) as captured:
            assert client.get(url).status_code == 200
        reads = [q["sql"] for q in captured if "agents_agentstep" in q["sql"]]
        assert len(reads) == 1
        assert "JOIN" in reads[0]

    def test_other_organizations_see_nothing(self, world, waiting_run):
        client = world.client(world.outsider)
        assert client.get("/approvals/").context["rows"] == []
        assert client.get(f"/agents/runs/{waiting_run.public_id}/").status_code == 404
        assert client.get("/api/v1/runs").json()["results"] == []


class TestSwitchAudit:
    @pytest.mark.django_db(transaction=True)
    def test_failed_audit_undoes_the_change(self, world):
        client = world.client(world.owner)
        client.raise_request_exception = False
        body = {"flag": "agents.execution", "enabled": "false"}
        with mock.patch.object(AuditEvent.objects, "create", side_effect=RuntimeError):
            assert client.post("/platform/switches/", body).status_code == 500
        assert not FlagOverride.all_tenants.exists()
        with tenant_context(world.org):
            broken = mock.patch.object(AuditEvent.objects, "create", side_effect=RuntimeError)
            with broken, pytest.raises(RuntimeError):
                flags.set_flag(Actor(world.access(world.owner)), "agents.execution", False)
            assert flags.is_enabled("agents.execution", world.org)

    def test_success_records_before_and_after(self, tenant):
        flags.set_flag(Actor(tenant.access(tenant.owner)), "agents.execution", False)
        event = AuditEvent.objects.get(action="platform.flag.changed")
        assert (event.metadata["before"], event.metadata["enabled"]) == (True, False)


class TestAdminSignIn:
    GOOD, BAD = "correct-horse-battery", "wrong"

    def attempt(self, client, password, url="/admin/login/?next=/admin/", **extra):
        body = {"username": "Owner@example.test", "password": password}
        return client.post(url, body, **extra)

    @pytest.fixture(autouse=True)
    def _staff(self, world):
        world.owner.is_staff = True
        world.owner.save()

    def test_limited_like_the_app(self, client):
        for _attempt in range(5):
            assert self.attempt(client, self.BAD).status_code == 200
        blocked = self.attempt(client, self.GOOD)
        assert blocked.status_code == 200
        assert b"Too many attempts" in blocked.content
        assert self.attempt(client, self.GOOD, REMOTE_ADDR="10.9.8.7").status_code == 302

    def test_both_forms_share_one_counter(self, client):
        for url in ["/admin/login/", "/sign-in/"] * 2 + ["/admin/login/"]:
            self.attempt(client, self.BAD, url)
        for url in ("/admin/login/", "/sign-in/"):
            assert b"Too many attempts" in self.attempt(client, self.GOOD, url).content

    def test_success_resets_and_non_staff_stay_out(self, world, client):
        for _attempt in range(4):
            self.attempt(client, self.BAD)
        assert self.attempt(client, self.GOOD).status_code == 302
        assert not [key for key in cache._cache if "login-failures" in key]
        body = {"username": "member@example.test", "password": self.GOOD}
        client.logout()
        assert client.post("/admin/login/", body).status_code == 200
        assert client.get("/admin/").status_code == 302

    def test_expired_window_between_calls_is_handled(self, client):
        with mock.patch.object(type(cache._connections["default"]), "incr", side_effect=ValueError):
            assert self.attempt(client, self.BAD).status_code == 200


def test_embedded_scheduler_connects_its_heartbeat():
    """`worker -B` spawns the scheduler on macOS: a new interpreter without django.setup()."""
    import subprocess
    import sys

    code = """
from celery.signals import after_task_publish, beat_embedded_init
import config.celery
assert not after_task_publish.receivers
beat_embedded_init.send(sender=None)
from apps.core import celery_signals, health
from unittest import mock
with mock.patch.object(health, "beat") as beat:
    after_task_publish.send(sender=health.SCHEDULED_TASK)
beat.assert_called_once_with("scheduler")
"""
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
