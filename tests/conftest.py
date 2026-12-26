import pytest
from django.core.cache import cache
from django.test import Client

from apps.access.catalogue import Plan, Role
from apps.access.policy import access_for
from apps.identity.models import User
from apps.tenancy.context import tenant_context
from apps.tenancy.models import Membership, Organization

PASSWORD = "correct-horse-battery"


class World:
    """Two organizations and helpers to act inside them."""

    def __init__(self):
        self.org = Organization.objects.create(name="Harbour", plan=Plan.ENTERPRISE)
        self.other = Organization.objects.create(name="Atelier", plan=Plan.ENTERPRISE)
        self.owner = self.person("owner@example.test", Role.OWNER)
        self.manager = self.person("manager@example.test", Role.MANAGER)
        self.member = self.person("member@example.test", Role.MEMBER)
        self.outsider = self.person("outsider@example.test", Role.OWNER, self.other)

    def person(self, email, role, org=None):
        user = User.objects.create_user(email, PASSWORD, display_name=email.split("@")[0].title())
        Membership.objects.create(organization=org or self.org, user=user, role=role)
        return user

    def access(self, user, org=None):
        return access_for(user, org or self.org)

    def client(self, user, **kwargs):
        client = Client(**kwargs)
        client.force_login(user)
        return client


@pytest.fixture(autouse=True)
def _clean_cache():
    cache.clear()


@pytest.fixture
def world(db):
    return World()


@pytest.fixture
def tenant(world):
    with tenant_context(world.org):
        yield world
