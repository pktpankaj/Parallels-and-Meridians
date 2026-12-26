"""The single access decision used by pages, APIs, background work and agents."""

from dataclasses import dataclass
from enum import StrEnum

from django.utils.translation import gettext as _

from apps.core.errors import AccessDenied, FeatureLocked

from .catalogue import FEATURES, PLAN_ORDER, ROLE_PERMISSIONS, Perm, Plan, Role


class State(StrEnum):
    INCLUDED = "included"
    LOCKED = "locked"
    MEMBERSHIP = "membership_required"
    DENIED = "denied"


@dataclass(frozen=True)
class Preview:
    """A reduced view of the workspace. It can only take access away."""

    role: str = ""
    plan: str = ""


@dataclass(frozen=True)
class Access:
    user: object
    organization: object
    role: str
    plan: str
    permissions: frozenset
    preview: Preview | None = None

    @classmethod
    def for_membership(cls, membership, preview=None):
        role, plan = membership.role, membership.organization.plan
        permissions = ROLE_PERMISSIONS[Role(role)]
        if membership.user and membership.user.is_staff:
            permissions = permissions | {Perm.OPERATOR}
        if preview and preview.role:
            permissions = permissions & ROLE_PERMISSIONS[Role(preview.role)]
            role = preview.role
        if preview and preview.plan:
            plan = min(plan, preview.plan, key=PLAN_ORDER.index)
        return cls(
            user=membership.user,
            organization=membership.organization,
            role=role,
            plan=plan,
            permissions=permissions,
            preview=preview,
        )

    @property
    def role_label(self):
        return Role(self.role).label

    @property
    def plan_label(self):
        return Plan(self.plan).label

    def can(self, permission):
        return permission in self.permissions

    def feature_state(self, key):
        feature = FEATURES[key]
        if feature.membership:
            return State.MEMBERSHIP
        included = PLAN_ORDER.index(self.plan) >= PLAN_ORDER.index(feature.plan)
        return State.INCLUDED if included else State.LOCKED

    def decide(self, permission=None, feature=None):
        # Permission first: someone without the right must not learn what an upgrade unlocks.
        if permission and not self.can(permission):
            return State.DENIED
        return self.feature_state(feature) if feature else State.INCLUDED

    def require(self, permission=None, feature=None):
        state = self.decide(permission, feature)
        if state == State.DENIED:
            raise AccessDenied(_("Your role does not allow this action."))
        if state != State.INCLUDED:
            raise FeatureLocked(_("Your current plan does not include this feature."))


def access_for(user, organization):
    """Re-read authority from the database. Returns None when it has been revoked."""
    from apps.tenancy.models import Membership

    membership = (
        Membership.objects.select_related("organization", "user")
        .filter(
            user=user,
            organization=organization,
            is_active=True,
            user__is_active=True,
            organization__is_active=True,
        )
        .first()
    )
    return Access.for_membership(membership) if membership else None
