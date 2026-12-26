"""Regression tests for docs/reviews/M01_CODEX_REREVIEW.md, named after its findings."""

import re
import uuid
from datetime import timedelta
from unittest import mock

import pytest
from django.db import connection, transaction
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from apps.access.catalogue import Perm, Plan
from apps.agents import dispatch, runtime
from apps.agents.models import AgentRun
from apps.agents.registry import Actor
from apps.agents.tasks import advance_run, resume_stalled_runs
from apps.core import health
from apps.core.errors import ConflictError, DomainError
from apps.core.models import AuditEvent
from apps.design import services
from apps.design.models import LiveTheme, ThemeVersion
from apps.shell.models import SavedView
from apps.tenancy.context import CrossTenantWrite, TenantContextMissing, tenant_context
from apps.tenancy.models import Membership
from tests.conftest import confirmation, preview_of

GOAL, DATA = "design.refresh_brand", {"accent": "#2F7D6B", "density": "compact"}


def fail_and_retry(world):
    """Approve, let the step fail on a changed theme, retry. Returns the run and the old ID."""
    owner = Actor(world.access(world.owner))
    run, _ = runtime.start(world.access(world.manager), GOAL, DATA, "retry")
    runtime.advance(run.pk)
    stale = preview_of(run)
    services.publish(owner, services.create_draft(owner, accent="#7775D8"))
    runtime.decide(owner.access, run, 2, stale, approve=True)
    runtime.advance(run.pk)
    runtime.retry(owner.access, run)
    runtime.advance(run.pk)
    run.refresh_from_db()
    assert run.status == "awaiting_approval"
    return run, stale


# ------------------------------------------------- P1-1: changes name their organization


class TestTenantIntent:
    @pytest.fixture
    def both(self, world):
        """The owner works in two organizations and has Harbour open in this tab."""
        Membership.objects.create(organization=world.other, user=world.owner, role="owner")
        self.tab = world.client(world.owner, org=world.org)
        self.switch(world.org)
        return world

    def switch(self, org):
        self.tab.post("/organization/", {"organization": str(org.public_id)})

    def assert_untouched(self, events):
        assert not AgentRun.all_tenants.exists()
        assert not ThemeVersion.all_tenants.exists()
        assert AuditEvent.objects.count() == events

    @pytest.mark.parametrize("cause", ["switched", "revoked"])
    def test_stale_page_changes_nothing_anywhere(
        self, both, cause, django_capture_on_commit_callbacks
    ):
        form = confirmation(self.tab, **DATA)
        if cause == "switched":
            self.switch(both.other)
        else:
            Membership.objects.filter(user=both.owner, organization=both.org).delete()
        events = AuditEvent.objects.count()
        api = {"goal": GOAL, "input": DATA}
        with (
            mock.patch.object(advance_run, "delay") as queued,
            django_capture_on_commit_callbacks(execute=True),
        ):
            self.tab.post("/agents/runs/", form)
            self.tab.post("/platform/design/draft/", DATA)
            self.tab.post("/platform/switches/", {"flag": "agents.execution", "enabled": "false"})
            response = self.tab.post(
                "/api/v1/runs",
                api,
                content_type="application/json",
                headers={"Idempotency-Key": "stale"},
            )
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "organization_changed"
        queued.assert_not_called()
        self.assert_untouched(events)
        now_in = {"X-Organization": str(both.other.public_id)}
        assert b"opened for another organization" in self.tab.get("/", headers=now_in).content

    def test_form_field_works_without_scripts(self, both):
        plain = both.client(both.owner, org=False)
        plain.post("/organization/", {"organization": str(both.other.public_id)})
        body = DATA | {"acting_organization": str(both.org.public_id)}
        plain.post("/platform/design/draft/", body)
        assert not ThemeVersion.all_tenants.exists()
        body["acting_organization"] = str(both.other.public_id)
        plain.post("/platform/design/draft/", body)
        assert ThemeVersion.all_tenants.get().organization == both.other

    def test_plan_is_bound_to_organization_person_and_input(self, both):
        form = confirmation(self.tab, **DATA)
        self.switch(both.other)
        # Even a caller that names the new organization cannot start the old plan there.
        moved = both.client(both.owner, org=both.other)
        moved.cookies = self.tab.cookies
        moved.post("/agents/runs/", form)
        both.client(both.manager).post("/agents/runs/", form)
        both.client(both.owner, org=both.other).post("/agents/runs/", {"confirmation": "x"})
        assert not AgentRun.all_tenants.exists()

    def test_same_organization_starts_once(self, both):
        form = confirmation(self.tab, **DATA) | {"accent": "#000000"}  # Extra input is ignored.
        first, again = (self.tab.post("/agents/runs/", form) for _ in range(2))
        assert first["Location"] == again["Location"]
        run = AgentRun.all_tenants.get()
        assert (run.organization, run.goal_input["accent"]) == (both.org, "#2F7D6B")

    def test_expired_plan_is_refused(self, both):
        form = confirmation(self.tab, **DATA)
        with mock.patch("time.time", return_value=timezone.now().timestamp() + 3700):
            self.tab.post("/agents/runs/", form)
        assert not AgentRun.all_tenants.exists()

    def test_api_requires_the_header(self, world):
        client = world.client(world.owner, org=False)
        for url in ("runs", f"runs/{uuid.uuid4()}/decision", f"runs/{uuid.uuid4()}/cancel"):
            response = client.post(f"/api/v1/{url}", {}, content_type="application/json")
            assert response.status_code == 400
            assert response.json()["error"]["code"] == "organization_required"
        assert client.get("/api/v1/runs").status_code == 200

    def test_every_tenant_form_carries_the_field(self, tenant):
        run, _ = runtime.start(tenant.access(tenant.manager), GOAL, DATA, "k")
        runtime.advance(run.pk)
        client = tenant.client(tenant.owner)
        client.post("/platform/design/draft/", DATA)
        client.post("/platform/inventory/views/", {"name": "Mine", "query": ""})
        neutral = {reverse(n) for n in ("logout", "set-preview", "switch-organization")}
        neutral.add(reverse("set_language"))
        found = 0
        urls = ["/", "/platform/design/", "/platform/switches/", "/platform/inventory/"]
        urls += [f"/agents/runs/{run.public_id}/", f"/agents/delegate/?goal={GOAL}"]
        for url in urls:
            html = client.get(url).content.decode()
            for tag, body in re.findall(r'(<form[^>]*method="post"[^>]*>)(.*?)</form>', html, re.S):
                action = re.search(r'action="([^"]*)"', tag)
                if action and action[1] in neutral:
                    continue
                assert 'name="acting_organization"' in body, (url, tag)
                found += 1
        assert found >= 8

    def test_outdated_page_reloads_instead_of_mixing_organizations(self, both):
        self.switch(both.other)
        response = self.tab.get("/agents/delegate/", HTTP_HX_REQUEST="true")
        assert response["HX-Refresh"] == "true"
        assert response.content == b""
        assert self.tab.get("/").status_code == 409  # A script that names the wrong one.


# ------------------------------------------------- P1-2: rows stay in their organization


class TestTenantWrites:
    @pytest.fixture
    def foreign(self, world):
        with tenant_context(world.other):
            actor = Actor(world.access(world.outsider, world.other))
            return services.publish(actor, services.create_draft(actor, accent="#7775D8"))

    @pytest.fixture
    def own(self, tenant):
        return services.create_draft(Actor(tenant.access(tenant.owner)), accent="#2F7D6B")

    def test_bulk_create(self, tenant, foreign):
        def row(number, **extra):
            return ThemeVersion(number=number, accent="#7775D8", **extra)

        with pytest.raises(CrossTenantWrite):
            ThemeVersion.objects.bulk_create([row(5), row(6, organization=tenant.other)])
        with pytest.raises(CrossTenantWrite):
            ThemeVersion.objects.bulk_create([row(5, based_on=foreign)])
        with pytest.raises(CrossTenantWrite):
            ThemeVersion.objects.bulk_create(
                [row(5)], update_conflicts=True, update_fields=["accent"]
            )
        assert ThemeVersion.objects.count() == 0
        ThemeVersion.objects.bulk_create([row(5), row(6)])
        assert {v.organization_id for v in ThemeVersion.objects.all()} == {tenant.org.pk}

    def test_update(self, tenant, own, foreign):
        for manager in (ThemeVersion.objects, ThemeVersion.all_tenants):
            for change in ({"organization": tenant.other}, {"organization_id": tenant.other.pk}):
                with pytest.raises(CrossTenantWrite):
                    manager.filter(pk=own.pk).update(**change)
        with pytest.raises(CrossTenantWrite):
            ThemeVersion.objects.filter(pk=own.pk).update(based_on=foreign)
        assert ThemeVersion.objects.filter(pk=foreign.pk).update(accent="#000000") == 0
        assert ThemeVersion.objects.filter(pk=own.pk).update(accent="#5B59BD") == 1

    def test_bulk_update(self, tenant, own, foreign):
        own.organization = tenant.other
        with pytest.raises(CrossTenantWrite):
            ThemeVersion.objects.bulk_update([own], ["accent"])
        own.refresh_from_db()
        for fields in (["organization"], ["based_on"]):
            with pytest.raises(CrossTenantWrite):
                ThemeVersion.objects.bulk_update([own], fields)
        with pytest.raises(CrossTenantWrite):
            ThemeVersion.objects.bulk_update([foreign], ["accent"])
        own.accent = "#5B59BD"
        assert ThemeVersion.objects.bulk_update([own], ["accent"]) == 1

    def test_relabelled_record_cannot_be_taken_over(self, tenant, foreign):
        foreign.organization = tenant.org
        for attempt in (foreign.save, lambda: foreign.save(update_fields=["accent"])):
            with pytest.raises(CrossTenantWrite), transaction.atomic():
                attempt()
        assert ThemeVersion.all_tenants.get(pk=foreign.pk).organization == tenant.other

    def test_references_and_deletes(self, tenant, own, foreign):
        own.based_on = foreign
        with pytest.raises(CrossTenantWrite):
            own.save()
        with pytest.raises(CrossTenantWrite):
            foreign.delete()
        with pytest.raises(CrossTenantWrite):
            LiveTheme.objects.create(organization=tenant.org, version=foreign)

    def test_restore_and_publish(self, tenant, foreign):
        actor = Actor(tenant.access(tenant.owner))
        for operation in (services.restore, services.publish):
            with pytest.raises(DomainError) as error:
                operation(actor, foreign)
            assert error.value.code == "not_found"
        assert services.live_version(tenant.org) is None
        first = services.publish(actor, services.create_draft(actor, accent="#2F7D6B"))
        services.publish(actor, services.create_draft(actor, accent="#5B59BD"))
        assert services.restore(actor, first) == first
        assert services.live_version(tenant.org) == first

    def test_service_refuses_an_actor_from_another_organization(self, tenant):
        actor = Actor(tenant.access(tenant.outsider, tenant.other))
        with pytest.raises(CrossTenantWrite):
            services.create_draft(actor, accent="#2F7D6B")

    def test_without_an_active_organization(self, world, foreign):
        row = ThemeVersion(number=9, accent="#7775D8", organization=world.org)
        for write in (
            row.save,
            foreign.delete,
            lambda: ThemeVersion.objects.bulk_create([row]),
            lambda: ThemeVersion.objects.bulk_update([foreign], ["accent"]),
            lambda: ThemeVersion.objects.update(accent="#000000"),
        ):
            with pytest.raises(TenantContextMissing):
                write()


# ------------------------------------------------- P1-3: decisions name the preview


class TestPreviewIdentity:
    @pytest.mark.parametrize("operation", ["approve", "reject"])
    @pytest.mark.parametrize("through", ["page", "api"])
    def test_old_page_cannot_decide_the_new_preview(
        self, tenant, operation, through, django_capture_on_commit_callbacks
    ):
        run, stale = fail_and_retry(tenant)
        assert preview_of(run) not in (None, stale)
        client = tenant.client(tenant.owner)
        events = AuditEvent.objects.count()
        with (
            mock.patch.object(advance_run, "delay") as queued,
            django_capture_on_commit_callbacks(execute=True),
        ):
            if through == "page":
                url = f"/agents/runs/{run.public_id}/{operation}/"
                for old in (str(stale), ""):
                    client.post(url, {"step": 2, "preview_id": old})
            else:
                url = f"/api/v1/runs/{run.public_id}/decision"
                body = {"step": 2, "approve": operation == "approve"}
                old = client.post(url, body | {"preview_id": str(stale)}, "application/json")
                assert (old.status_code, old.json()["error"]["code"]) == (409, "stale_preview")
                assert client.post(url, body, "application/json").status_code == 400
        run.refresh_from_db()
        assert run.status == "awaiting_approval"
        assert run.steps.get(position=2).decided_by is None
        assert AuditEvent.objects.count() == events
        queued.assert_not_called()

        runtime.decide(tenant.access(tenant.owner), run, 2, preview_of(run), approve=False)
        with pytest.raises(ConflictError):
            runtime.decide(tenant.access(tenant.owner), run, 2, preview_of(run), approve=False)

    def test_page_submits_the_preview_it_shows(self, tenant):
        run, stale = fail_and_retry(tenant)
        html = tenant.client(tenant.owner).get(f"/agents/runs/{run.public_id}/").content.decode()
        assert f'name="preview_id" value="{preview_of(run)}"' in html
        assert str(stale) not in html


# ------------------------------------------------- P1-4 and P2-3: who sees platform facts


class TestDiagnosticsVisibility:
    PRIVATE = ("MySQL", "SQLite", "sqlite", "local convenience")

    @pytest.fixture
    def run(self, world):
        with tenant_context(world.org):
            run, _ = runtime.start(world.access(world.owner), "platform.health_review", {}, "k")
            runtime.advance(run.pk)
        return run

    def responses(self, client, run):
        detail = client.get(f"/api/v1/runs/{run.public_id}").json()
        listed = client.get("/api/v1/runs").json()["results"][0]
        page = client.get(f"/agents/runs/{run.public_id}/").content.decode()
        fragment = client.get(f"/agents/runs/{run.public_id}/", HTTP_HX_REQUEST="true")
        return detail, listed, page, fragment.content.decode()

    def test_manager_sees_the_run_but_not_its_result(self, world, run):
        detail, listed, page, fragment = self.responses(world.client(world.manager), run)
        for body in (detail, listed):
            assert body["status"] == "completed"
            assert body["steps"][0]["withheld"] is True
            assert body["steps"][0]["result"] == {}
        for html in (page, fragment):
            assert "Your role does not include the details" in html
            assert "Show evidence" not in html
            assert "healthy" not in html

    def test_tenant_owner_sees_status_only(self, world, run):
        detail, listed, page, fragment = self.responses(world.client(world.owner), run)
        for body in (detail, listed):
            checks = body["steps"][0]["result"]["checks"]
            assert {key for check in checks for key in check} == {"name", "state"}
        screen = world.client(world.owner).get("/platform/diagnostics/").content.decode()
        for text in (str(detail), str(listed), page, fragment, screen):
            assert "database" in text
            assert not [word for word in self.PRIVATE if word in text]

    def test_operator_sees_everything_until_previewing_less(self, world, run):
        world.owner.is_staff = True
        world.owner.save()
        client = world.client(world.owner)
        detail, listed, page, _fragment = self.responses(client, run)
        for body in (detail, listed):
            assert body["steps"][0]["result"]["checks"][0]["detail"]
        assert "local convenience" in page or "MySQL" in page
        assert b"Django</dt>" in client.get("/platform/diagnostics/").content
        client.post("/preview/", {"role": "admin"})
        assert b"Django</dt>" not in client.get("/platform/diagnostics/").content

    def test_no_tenant_role_is_an_operator(self, world):
        assert not world.access(world.owner).can(Perm.OPERATOR)

    def test_failed_step_does_not_leak_through_the_run(self, world, run):
        run.steps.update(status="failed", error="host 10.0.0.1 refused")
        AgentRun.all_tenants.filter(pk=run.pk).update(
            status="failed", error="host 10.0.0.1 refused"
        )
        for body in self.responses(world.client(world.manager), run):
            assert "10.0.0.1" not in str(body)

    def test_ordinary_results_stay_visible_to_the_delegator(self, tenant):
        run, _ = runtime.start(tenant.access(tenant.manager), GOAL, DATA, "brand")
        runtime.advance(run.pk)
        steps = tenant.client(tenant.manager).get(f"/api/v1/runs/{run.public_id}").json()["steps"]
        assert not any(step["withheld"] for step in steps)
        assert steps[0]["result"]["checks"]
        assert steps[2]["preview"]

    def test_backlog_is_for_operators_only(self, world):
        outsider = world.client(world.outsider)
        before = outsider.get("/readyz").json()["checks"]
        with tenant_context(world.org):
            runtime.start(world.access(world.manager), GOAL, DATA, "k")
        AgentRun.all_tenants.update(updated_at=timezone.now() - timedelta(minutes=1))
        assert outsider.get("/readyz").json()["checks"] == before
        assert "agent_runs" not in before
        assert b"agent_runs" not in outsider.get("/platform/diagnostics/").content
        world.outsider.is_staff = True
        world.outsider.save()
        assert b"task queue: 1" in outsider.get("/platform/diagnostics/").content
        assert health.OPERATOR_CHECKS["agent_runs"]()[0] == health.WARN


# ------------------------------------------------- P1-5: the stored page is public


def test_offline_page_is_identical_for_everyone(world, client):
    anonymous = client.get("/offline/").content
    signed_in = world.client(world.owner)
    signed_in.post("/platform/inventory/views/", {"name": ""})  # Leaves a message waiting.
    assert signed_in.get("/offline/").content == anonymous
    assert world.client(world.outsider).get("/offline/").content == anonymous
    for private in (b"csrf", b"theme.css", b"messages", str(world.org.public_id).encode()):
        assert private not in anonymous
    assert b"Give the view a name" in signed_in.get("/").content  # Still there for its owner.
    worker = client.get("/sw.js").content.decode()
    assert 'credentials: "omit"' in worker


# ------------------------------------------------- P1-6 (server side) and P2-7


def test_field_errors_are_attached_to_their_field(world):
    body = {"goal": GOAL, "accent": "#123", "density": "huge"}
    html = world.client(world.manager).post("/agents/plan/", body).content.decode()
    for name in ("accent", "density"):
        assert f'aria-invalid="true" aria-describedby="e-{name}"' in html
        assert f'id="e-{name}"' in html
    assert 'value="#123"' in html


@pytest.mark.parametrize("htmx", [True, False])
def test_invalid_preview_gives_no_verdict(world, htmx):
    client = world.client(world.owner)
    extra = {"HTTP_HX_REQUEST": "true"} if htmx else {}
    bad = client.get("/platform/design/?accent=%23123", **extra).content.decode()
    assert 'id="accent-error"' in bad
    assert "This colour works" not in bad
    assert "Primary action" not in bad
    if not htmx:
        assert 'value="#123" aria-describedby="accent-error" aria-invalid="true"' in bad
    good = client.get("/platform/design/?accent=%232F7D6B", **extra).content.decode()
    assert "This colour works" in good
    assert 'id="accent-error"' not in good
    french = client.get("/platform/design/?accent=%23123", headers={"Accept-Language": "fr"})
    assert "Utilisez une couleur" in french.content.decode()


# ------------------------------------------------- P2-1: late publishers


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("old", ["accepted", "refused"])
def test_late_publisher_cannot_describe_the_next_hand_over(world, old):
    """The first publish finishes only after an approval queued the run again."""
    refused = ConnectionError("refused")
    owner = world.access(world.owner)
    with tenant_context(world.org):
        run, _ = runtime.start(world.access(world.manager), GOAL, DATA, "k")
        run.refresh_from_db()
        first = run.dispatch_generation

        def approve_meanwhile(*args):
            new = mock.patch.object(
                advance_run, "delay", side_effect=refused if old == "accepted" else None
            )
            with new:
                runtime.decide(owner, run, 2, preview_of(run), approve=True)
            if old == "refused":
                raise refused

        with mock.patch.object(advance_run, "delay", side_effect=approve_meanwhile):
            assert dispatch.publish(run.pk, world.org.pk, first) is (old == "accepted")
    run.refresh_from_db()
    assert run.dispatch_generation == first + 1
    assert run.dispatch_attempts == 1
    if old == "accepted":
        assert (run.dispatched_at, run.dispatch_error) == (None, "ConnectionError")
        assert run.waiting_for_queue
        # Recovered after the short grace period, not after the six-minute stall limit.
        AgentRun.all_tenants.update(updated_at=timezone.now() - timedelta(seconds=15))
        resume_stalled_runs()
    else:
        assert run.dispatched_at
        assert not run.waiting_for_queue
        advance_run(run.pk, world.org.pk)
    for _duplicate in range(2):
        advance_run(run.pk, world.org.pk)
    run.refresh_from_db()
    assert run.status == "completed"
    assert AuditEvent.objects.filter(action="design.theme.published").count() == 1


# ------------------------------------------------- P2-4 and P2-5: plan locks


def test_palette_uses_the_navigation_decision(world):
    def places(user, query):
        response = world.client(user).get("/command/", {"q": query})
        return {place["url"]: place["locked"] for place in response.context["places"]}

    assert places(world.owner, "a")["/agents/"] == ""
    assert places(world.owner, "approvals") == {"/approvals/": ""}
    assert places(world.owner, "talent")["/modules/M36/"] == "talent.membership"
    assert "/agents/" not in places(world.member, "a")
    world.org.plan = Plan.EVOLVE
    world.org.save()
    assert places(world.owner, "agents")["/agents/"] == "agents.core"
    assert places(world.owner, "approvals") == {}
    html = world.client(world.owner).get("/command/?q=agents").content.decode()
    assert 'href="/agents/"' not in html
    assert "/features/agents.core/" in html


def test_home_reads_a_bounded_slice_only_when_allowed(tenant):
    AgentRun.objects.bulk_create(
        AgentRun(agent_key="brand-steward", goal_key=GOAL, idempotency_key=str(n))
        for n in range(200)
    )

    def run_queries(user):
        with CaptureQueriesContext(connection) as captured:
            response = tenant.client(user).get("/")
        assert response.status_code == 200
        return response, [q["sql"] for q in captured if "agents_agentrun" in q["sql"]]

    response, queries = run_queries(tenant.owner)
    assert len(response.context["recent_runs"]) == 5
    assert all("LIMIT 5" in sql or "COUNT(" in sql for sql in queries), queries
    assert run_queries(tenant.member)[1] == []
    tenant.org.plan = Plan.EVOLVE
    tenant.org.save()
    assert run_queries(tenant.owner)[1] == []


def test_saved_view_can_still_be_managed(world):
    client = world.client(world.owner)
    client.post("/platform/inventory/views/", {"name": "Mine", "query": "sort=state&dir=desc"})
    assert SavedView.all_tenants.get().query == "sort=state&dir=desc"


def test_pending_previews_get_an_id_when_upgrading(tenant):
    from importlib import import_module

    from django.apps import apps

    run, _ = runtime.start(tenant.access(tenant.manager), GOAL, DATA, "k")
    runtime.advance(run.pk)
    run.steps.update(preview_id=None)
    import_module("apps.agents.migrations.0003_review_safety").identify_pending_previews(apps, None)
    assert preview_of(run)
    assert preview_of(run, position=0) is None
