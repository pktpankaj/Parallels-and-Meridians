"""Real threads against a real server database. SQLite cannot exercise row locks."""

import threading

import pytest
from django.db import connection, connections

from apps.agents import runtime
from apps.agents.models import AgentRun
from apps.agents.registry import Actor
from apps.core.errors import ConflictError
from apps.design import services
from apps.design.models import ThemeVersion
from apps.tenancy.context import tenant_context
from tests.conftest import preview_of

pytestmark = [
    pytest.mark.django_db(transaction=True),
    pytest.mark.skipif(connection.vendor != "mysql", reason="Needs MySQL row locks."),
]


def together(org, *jobs):
    barrier, outcomes = threading.Barrier(len(jobs)), []

    def work(job):
        try:
            with tenant_context(org):
                barrier.wait()
                outcomes.append(job())
        except Exception as exc:
            outcomes.append(exc)
        finally:
            connections.close_all()

    threads = [threading.Thread(target=work, args=(job,)) for job in jobs]
    [thread.start() for thread in threads]
    [thread.join(30) for thread in threads]
    return outcomes


def test_parallel_drafts_get_distinct_numbers(world):
    actor = Actor(world.access(world.owner))
    results = together(
        world.org, *[lambda: services.create_draft(actor, accent="#7775D8").number] * 6
    )
    assert sorted(results) == [1, 2, 3, 4, 5, 6]


def test_only_one_of_two_competing_drafts_goes_live(world):
    actor = Actor(world.access(world.owner))
    with tenant_context(world.org):
        drafts = [services.create_draft(actor, accent=c) for c in ("#7775D8", "#2F7D6B")]
    results = together(world.org, *[lambda d=d: services.publish(actor, d) for d in drafts])
    assert sum(isinstance(r, ConflictError) for r in results) == 1


def test_duplicate_requests_deliveries_and_decisions_apply_once(world):
    manager, owner = world.access(world.manager), world.access(world.owner)
    data = {"accent": "#2F7D6B"}
    goal = "design.refresh_brand"
    started = together(world.org, *[lambda: runtime.start(manager, goal, data, "same")[0].pk] * 4)
    assert len(set(started)) == 1, started
    with tenant_context(world.org):
        run = AgentRun.objects.get()
        together(world.org, *[lambda: runtime.advance(run.pk)] * 4)
        assert ThemeVersion.objects.count() == 1
        seen = preview_of(run)
        decisions = together(
            world.org, *[lambda: runtime.decide(owner, run, 2, seen, approve=True).pk] * 4
        )
        assert sum(isinstance(d, ConflictError) for d in decisions) == 3
        together(world.org, *[lambda: runtime.advance(run.pk)] * 3)
        run.refresh_from_db()
        assert run.status == "completed"
        assert services.live_version(world.org).number == 1


def test_approvals_page_survives_decisions_in_flight(world):
    """Readers load every approval view while owners decide. Nothing may fail or look mixed."""
    manager, owner = world.access(world.manager), world.access(world.owner)
    with tenant_context(world.org):
        runs = [
            runtime.start(manager, "design.refresh_brand", {"accent": "#2F7D6B"}, f"r{n}")[0]
            for n in range(12)
        ]
        assert AgentRun.objects.filter(status="awaiting_approval").count() == 12
    done = threading.Event()
    mixed = []

    def decide():
        try:
            for run in runs:
                runtime.decide(owner, run, 2, preview_of(run), approve=False)
        finally:
            done.set()
        return "decided"

    def read():
        client, loads = world.client(world.owner), 0
        while not done.is_set() or loads < 3:
            assert client.get("/approvals/").status_code == 200
            for run in client.get("/api/v1/runs").json()["results"]:
                waiting = any(s["status"] == "awaiting_approval" for s in run["steps"])
                if waiting != (run["status"] == "awaiting_approval"):
                    mixed.append(run)
            loads += 1
        return loads

    results = together(world.org, decide, read, read, read)
    assert "decided" in results
    assert all(r == "decided" or isinstance(r, int) for r in results), results
    assert mixed == []


def test_parallel_switch_changes_leave_a_true_history(world):
    from apps.core import flags
    from apps.core.models import AuditEvent

    actor = Actor(world.access(world.owner))
    results = together(
        world.org,
        *[
            lambda v=v: flags.set_flag(actor, "agents.execution", v).enabled
            for v in (False, True) * 3
        ],
    )
    assert not [r for r in results if isinstance(r, Exception)], results
    history = [e.metadata for e in AuditEvent.objects.order_by("id")]
    assert len(history) == 6
    state = True
    for entry in history:
        assert entry["before"] is state
        state = entry["enabled"]
    assert flags.is_enabled("agents.execution", world.org) is state


def test_parallel_password_guesses_cannot_exceed_the_limit(world):
    from unittest import mock

    from django.contrib.auth import forms

    body = {"username": "owner@example.test", "password": "wrong"}
    from django.test import Client

    with mock.patch.object(forms, "authenticate", return_value=None) as checked:
        together(world.org, *[lambda: Client().post("/admin/login/", body).status_code] * 12)
    assert checked.call_count == 5


def test_parallel_guesses_on_redis_share_one_limit(world, redis_cache):
    from unittest import mock

    from django.contrib.auth import forms
    from django.test import Client

    body = {"username": "owner@example.test", "password": "wrong"}
    with mock.patch.object(forms, "authenticate", return_value=None) as checked:
        together(
            world.org,
            *[
                lambda url=url: Client().post(url, body).status_code
                for url in ("/admin/login/", "/sign-in/") * 8
            ],
        )
    assert checked.call_count == 5
    keys = list(redis_cache.scan_iter(f"{redis_cache.prefix}*login-failures*"))
    assert [redis_cache.pttl(key) > 0 for key in keys] == [True]


def test_old_and_current_decisions_race(world):
    """Only the decision about the pending preview counts, however the two arrive."""
    from apps.core.models import AuditEvent
    from tests.test_review import fail_and_retry

    owner = world.access(world.owner)
    with tenant_context(world.org):
        run, stale = fail_and_retry(world)
        current = preview_of(run)
    results = together(
        world.org,
        *[
            lambda p=p, a=a: runtime.decide(owner, run, 2, p, approve=a).pk
            for p, a in [(stale, True), (stale, False), (current, True), (current, True)]
        ],
    )
    assert sum(isinstance(r, ConflictError) for r in results) == 3, results
    decided = AuditEvent.objects.filter(action__startswith="agents.approval.app")
    assert decided.count() == 2  # The first round, and one now.
    assert not AuditEvent.objects.filter(action="agents.approval.rejected").exists()
