import os
import subprocess
import sys

import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.core import health
from apps.shell.catalogue import AVAILABLE, BUILT, GROUPS, MODULES, PLANNED
from apps.shell.models import SavedView
from apps.tenancy.models import Membership


def test_catalogue_matches_the_canonical_document():
    call_command("sync_catalogue", "--check")
    assert len(MODULES) == 40
    assert sorted(n for group in GROUPS for n in group.modules) == list(range(1, 41))


def test_only_real_screens_are_marked_built():
    for (code, name), (_state, route) in BUILT.items():
        assert name in MODULES[code].screens, name
        reverse(route)
    assert [m.code for m in MODULES.values() if m.state == AVAILABLE] == ["M01"]
    assert MODULES["M14"].state == PLANNED


PAGES = [
    "/", "/agents/", "/approvals/", "/activity/", "/platform/inventory/", "/platform/design/",
    "/platform/components/", "/platform/breakpoints/", "/platform/diagnostics/",
    "/platform/switches/", "/modules/M14/", "/modules/M01/", "/command/?q=inv",
    "/agents/delegate/", "/agents/delegate/?goal=design.refresh_brand",
    "/features/agents.core/", "/platform/inventory/M24/",
]  # fmt: skip


@pytest.mark.parametrize("url", PAGES)
def test_pages_render(world, url):
    response = world.client(world.owner).get(url)
    assert response.status_code == 200
    assert "Content-Security-Policy" in response


def test_home_query_count_is_bounded(world, django_assert_max_num_queries):
    client = world.client(world.owner)
    with django_assert_max_num_queries(20):
        client.get("/")


def test_talent_module_page_is_not_unlocked_by_any_plan(world):
    assert world.client(world.owner).get("/modules/M36/").status_code == 403


def test_navigation_hides_denied_groups_and_locks_features(world):
    world.org.plan = "evolve"
    world.org.save()
    owner = world.client(world.owner).get("/").content.decode()
    member = world.client(world.member).get("/").content.decode()
    assert "/features/agents.core/" in owner
    assert 'data-group="platform"' in owner
    assert 'data-group="platform"' not in member


def test_inventory_filters_sorts_and_exports(world):
    client = world.client(world.owner)
    page = client.get("/platform/inventory/?group=operations&sort=screen&dir=desc")
    names = [row["screen"].lower() for row in page.context["page"]]
    assert names == sorted(names, reverse=True)
    assert page.context["page"].paginator.count == sum(
        len(m.screens) for m in MODULES.values() if m.group.key == "operations"
    )
    assert client.get("/platform/inventory/?q=zzzz&page=99").status_code == 200
    export = client.get("/platform/inventory/?state=available&format=csv").content.decode()
    assert len(export.strip().splitlines()) == 6
    assert (
        "Area</"
        not in client.get("/platform/inventory/?hide=area", HTTP_HX_REQUEST="true").content.decode()
    )


def test_saved_views_are_private(world):
    Membership.objects.filter(user=world.manager).update(role="admin")
    owner, other = world.client(world.owner), world.client(world.manager)
    owner.post("/platform/inventory/views/", {"name": "Ops", "query": "group=operations&evil=1"})
    view = SavedView.all_tenants.get()
    assert view.query == "group=operations"
    owner.post("/platform/inventory/views/", {"name": "Ops", "query": ""})
    assert SavedView.all_tenants.count() == 1
    assert b"Ops</a>" not in other.get("/platform/inventory/").content
    assert other.post(f"/platform/inventory/views/{view.pk}/delete/").status_code == 404
    owner.post(f"/platform/inventory/views/{view.pk}/delete/")
    assert not SavedView.all_tenants.exists()


def test_probes(client, db, monkeypatch):
    assert client.get("/healthz").json() == {"status": "ok"}
    ready = client.get("/readyz")
    assert ready.status_code == 200
    assert "detail" not in ready.content.decode()

    def down():
        raise ConnectionError("host 10.0.0.1 refused")

    monkeypatch.setitem(health.CHECKS, "database", down)
    failing = client.get("/readyz")
    assert failing.status_code == 503
    assert "10.0.0.1" not in failing.content.decode()


def test_request_id_is_kept_only_when_safe(client, db):
    assert client.get("/healthz", headers={"X-Request-ID": "abcdef123456"})["X-Request-ID"] == (
        "abcdef123456"
    )
    assert client.get("/healthz", headers={"X-Request-ID": "bad id\t{}"})["X-Request-ID"] != (
        "bad id\t{}"
    )


def test_admin_renders_for_staff_only(world):
    assert world.client(world.owner).get("/admin/").status_code == 302
    world.owner.is_staff = world.owner.is_superuser = True
    world.owner.save()
    client = world.client(world.owner)
    for path in ("", "identity/user/", "tenancy/organization/", "core/auditevent/",
                 "agents/agentrun/", "design/themeversion/"):  # fmt: skip
        assert client.get(f"/admin/{path}").status_code == 200, path
    assert client.get("/admin/core/auditevent/add/").status_code == 403


def test_production_refuses_to_start_without_configuration():
    env = {"PATH": os.environ["PATH"], "DJANGO_SETTINGS_MODULE": "config.settings.prod"}
    result = subprocess.run(
        [sys.executable, "manage.py", "check"], env=env, capture_output=True, text=True, check=False
    )
    assert result.returncode != 0
    assert "SECRET_KEY is required" in result.stderr


def test_no_missing_migrations(db):
    call_command("makemigrations", "--check", "--dry-run", verbosity=0)
