import pytest

from apps.agents.registry import Actor
from apps.core.models import AuditEvent
from apps.design import services
from apps.design.models import ThemeVersion
from apps.tenancy.context import CrossTenantWrite, TenantContextMissing, tenant_context
from apps.tenancy.models import Membership


def test_tenant_queries_fail_closed_without_context(world):
    with pytest.raises(TenantContextMissing):
        ThemeVersion.objects.count()


def test_rows_are_invisible_and_unwritable_across_tenants(world):
    with tenant_context(world.org):
        theme = services.create_draft(Actor(world.access(world.owner)), accent="#7775D8")
    with tenant_context(world.other):
        assert ThemeVersion.objects.count() == 0
        with pytest.raises(CrossTenantWrite):
            theme.save()


def test_same_number_sequence_per_tenant(world):
    for org, user in ((world.org, world.owner), (world.other, world.outsider)):
        with tenant_context(org):
            theme = services.create_draft(Actor(world.access(user, org)), accent="#7775D8")
            assert theme.number == 1


def test_cannot_switch_to_an_organization_without_membership(world):
    client = world.client(world.owner)
    response = client.post("/organization/", {"organization": str(world.other.public_id)})
    assert response.status_code == 404
    assert "Harbour" in client.get("/").content.decode()


def test_switching_changes_context_and_forged_session_falls_back(world):
    Membership.objects.create(organization=world.other, user=world.owner, role="viewer")
    client = world.client(world.owner, org=False)
    assert client.get("/api/v1/context").json()["organization"]["name"] == "Atelier"
    client.post("/organization/", {"organization": str(world.org.public_id)})
    assert client.get("/api/v1/context").json()["role"] == "owner"
    Membership.objects.filter(organization=world.org, user=world.owner).update(is_active=False)
    assert client.get("/api/v1/context").json()["organization"]["name"] == "Atelier"


def test_no_membership_means_no_workspace(world):
    Membership.objects.filter(user=world.member).delete()
    client = world.client(world.member)
    assert client.get("/").status_code == 403
    assert client.get("/api/v1/context").status_code == 403


def test_audit_is_append_only_and_redacts(tenant):
    event = Actor(tenant.access(tenant.owner)).record(
        "test.event", metadata={"api_key": "abc", "nested": [{"password": "x", "ok": 1}]}
    )
    assert event.metadata == {
        "api_key": "[redacted]",
        "nested": [{"password": "[redacted]", "ok": 1}],
    }
    for change in (event.save, event.delete, AuditEvent.objects.all().delete):
        with pytest.raises(TypeError):
            change()
