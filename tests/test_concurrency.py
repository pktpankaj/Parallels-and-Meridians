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
        decisions = together(
            world.org, *[lambda: runtime.decide(owner, run, 2, approve=True).pk] * 4
        )
        assert sum(isinstance(d, ConflictError) for d in decisions) == 3
        together(world.org, *[lambda: runtime.advance(run.pk)] * 3)
        run.refresh_from_db()
        assert run.status == "completed"
        assert services.live_version(world.org).number == 1
