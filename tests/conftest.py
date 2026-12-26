import os
import uuid

import pytest
import redis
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

    def client(self, user, org=None, **kwargs):
        """A signed-in browser. Like our pages, it names its organization on every request.

        Pass org=False for a caller that does not.
        """
        if org is None:
            first = Membership.objects.filter(user=user, is_active=True).first()
            org = first.organization if first else False
        headers = {"X-Organization": str(org.public_id)} if org else {}
        client = Client(headers=headers, **kwargs)
        client.force_login(user)
        return client


def preview_of(run, position=2):
    """The ID of the preview a person would see now."""
    return run.steps.get(position=position).preview_id


def confirmation(client, **values):
    """Ask for a plan as a person does, and return what the Start button would send."""
    response = client.post("/agents/plan/", {"goal": "design.refresh_brand", **values})
    return {"confirmation": response.context["confirmation"]}


@pytest.fixture
def redis_cache(settings):
    """Django's cache on a real Redis, under a private prefix. Yields the raw client."""
    url = os.environ.get("REDIS_URL")
    if not url:
        if os.environ.get("CI"):
            pytest.fail("CI must run the Redis tests, but REDIS_URL is not set.")
        pytest.skip("Needs REDIS_URL.")
    prefix = f"test-{uuid.uuid4().hex}"
    settings.CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": url,
            "KEY_PREFIX": prefix,
        }
    }
    client = redis.from_url(url)
    client.prefix = prefix
    yield client
    for key in client.scan_iter(f"{prefix}*"):
        client.delete(key)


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
