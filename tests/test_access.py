import pytest
from django.urls import get_resolver, reverse

from apps.access.catalogue import FEATURES, Perm, Plan, Role
from apps.access.policy import Access, Preview
from apps.tenancy.models import Membership, Organization


def test_plan_and_permission_are_separate_decisions(world):
    world.org.plan = Plan.EVOLVE
    world.org.save()
    # Manager may delegate, but the plan lacks agents. Member lacks the right regardless of plan.
    assert world.access(world.manager).decide(Perm.AGENTS_DELEGATE, "agents.core") == "locked"
    assert world.access(world.member).decide(Perm.AGENTS_DELEGATE, "agents.core") == "denied"
    locked = world.client(world.manager).get("/agents/")
    denied = world.client(world.member).get("/agents/")
    assert (locked.status_code, denied.status_code) == (403, 403)
    assert b"Available from" in locked.content
    assert b"Available from" not in denied.content


def test_api_reports_distinct_codes(world):
    world.org.plan = Plan.EVOLVE
    world.org.save()
    locked = world.client(world.manager).get("/api/v1/runs")
    denied = world.client(world.member).get("/api/v1/runs")
    assert locked.json()["error"]["code"] == "entitlement_locked"
    assert denied.json()["error"]["code"] == "permission_denied"
    assert locked.json()["error"]["request_id"] == locked["X-Request-ID"]


def test_no_plan_unlocks_talent_membership():
    membership = Membership(role=Role.OWNER, organization=Organization(plan=Plan.EMINENCE))
    membership.user_id = None
    access = Access.for_membership(
        type("M", (), {"role": "owner", "user": None, "organization": membership.organization})
    )
    assert access.feature_state("talent.membership") == "membership_required"
    others = [key for key, feature in FEATURES.items() if not feature.membership]
    assert all(access.feature_state(key) == "included" for key in others)


@pytest.mark.parametrize("role", Role.values)
@pytest.mark.parametrize("plan", Plan.values)
def test_preview_never_adds_access(world, role, plan):
    membership = Membership.objects.select_related("organization", "user").get(user=world.manager)
    membership.organization.plan = Plan.ELITE
    actual = Access.for_membership(membership)
    previewed = Access.for_membership(membership, Preview(role, plan))
    assert previewed.permissions <= actual.permissions
    for key in FEATURES:
        if previewed.feature_state(key) == "included":
            assert actual.feature_state(key) == "included"


def test_preview_flow_reduces_then_restores(world):
    client = world.client(world.owner)
    assert client.get("/platform/diagnostics/").status_code == 200
    client.post("/preview/", {"role": "member", "plan": "evolve"})
    assert client.get("/platform/diagnostics/").status_code == 403
    assert client.get("/api/v1/context").json()["plan"] == "evolve"
    client.post("/preview/", {"exit": "1"})
    assert client.get("/platform/diagnostics/").status_code == 200


def test_member_cannot_use_preview(world):
    client = world.client(world.member)
    client.post("/preview/", {"role": "owner", "plan": "eminence"})
    context = client.get("/api/v1/context").json()
    assert (context["role"], context["preview"]) == ("member", False)


PUBLIC = {
    "healthz", "readyz", "manifest", "service-worker", "offline", "theme-css", "login", "logout",
    "set_language",
}  # fmt: skip


def test_every_other_route_requires_sign_in(client, db):
    checked = 0
    values = {
        "code": "M14", "key": "agents.core", "pk": 1, "operation": "draft",
        "public_id": "6b0c4d1e-0000-4000-8000-000000000000",
    }  # fmt: skip
    for name, entry in get_resolver().reverse_dict.items():
        if not isinstance(name, str) or name in PUBLIC:
            continue
        params = entry[0][0][1]
        url = reverse(name, kwargs={param: values[param] for param in params})
        response = client.get(url)
        assert response.status_code in (302, 401, 403), url
        if response.status_code == 302:
            assert response["Location"].startswith("/sign-in/"), url
        checked += 1
    assert checked > 25


def test_member_cannot_reach_platform_or_agent_writes(world):
    client = world.client(world.member)
    for url in ("/platform/inventory/", "/platform/design/", "/approvals/", "/activity/"):
        assert client.get(url).status_code == 403, url
    for url in ("/platform/switches/", "/platform/design/draft/", "/agents/runs/"):
        assert client.post(url, {}).status_code == 403, url


def test_manager_can_draft_but_not_publish(world):
    from apps.design.models import LiveTheme, ThemeVersion

    client = world.client(world.manager)
    client.post("/platform/design/draft/", {"accent": "#2F7D6B", "density": "compact"})
    version = ThemeVersion.all_tenants.get()
    client.post("/platform/design/publish/", {"version": str(version.public_id)})
    assert not LiveTheme.all_tenants.exists()


def test_csrf_is_enforced(world):
    client = world.client(world.owner, enforce_csrf_checks=True)
    assert client.post("/platform/switches/", {"flag": "agents.execution"}).status_code == 403
    response = client.post("/api/v1/runs", {}, content_type="application/json")
    assert response.status_code == 403


def test_sign_in_is_throttled(world, client):
    body = {"username": "owner@example.test", "password": "wrong"}
    for _attempt in range(5):
        client.post("/sign-in/", body)
    body["password"] = "correct-horse-battery"
    assert b"Too many attempts" in client.post("/sign-in/", body).content
    other = {"username": "Manager@Example.test", "password": "correct-horse-battery"}
    assert client.post("/sign-in/", other).status_code == 302


def test_sign_in_rejects_external_redirect(world, client):
    body = {"username": "owner@example.test", "password": "correct-horse-battery"}
    response = client.post("/sign-in/?next=https://evil.example/", body)
    assert response["Location"] == "/"
