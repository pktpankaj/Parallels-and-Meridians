"""Central catalogue of roles, permissions, plans and feature entitlements.

Screens, APIs, background jobs and agents all ask this catalogue, so nothing hardcodes a plan.
M04 will move role definitions into tenant configuration. M06 will move plan mapping into the
billing-backed entitlement service. Both replace the data here, not the callers.

The plan mapping is PROVISIONAL: the owner has not approved pricing or entitlements.
"""

from dataclasses import dataclass

from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    OWNER = "owner", _("Owner")
    ADMIN = "admin", _("Administrator")
    MANAGER = "manager", _("Manager")
    MEMBER = "member", _("Member")
    VIEWER = "viewer", _("Viewer")


class Plan(models.TextChoices):
    EVOLVE = "evolve", "Evolve"
    ELITE = "elite", "Elite"
    ENTERPRISE = "enterprise", "Enterprise"
    EMINENCE = "eminence", "Eminence"


PLAN_ORDER = [plan.value for plan in Plan]


class Perm:
    HOME = "home.view"
    PEOPLE = "people.view"
    COMMERCIAL = "commercial.view"
    OPERATIONS = "operations.view"
    CUSTOMERS = "customers.view"
    INTELLIGENCE = "intelligence.view"
    TALENT = "talent.view"
    PLATFORM = "platform.view"
    DIAGNOSTICS = "platform.diagnostics"
    FLAGS = "platform.flags.manage"
    THEME_VIEW = "design.view"
    THEME_DRAFT = "design.draft"
    THEME_PUBLISH = "design.publish"
    AGENTS_VIEW = "agents.view"
    AGENTS_DELEGATE = "agents.delegate"
    AGENTS_APPROVE = "agents.approve"
    ACTIVITY = "activity.view"
    PREVIEW = "access.preview"
    # Platform operators only: details of infrastructure that all organizations share.
    OPERATOR = "platform.operator"


# No tenant role includes OPERATOR. See Access.for_membership.
ALL_PERMISSIONS = frozenset(
    value for name, value in vars(Perm).items() if not name.startswith("_")
) - {Perm.OPERATOR}

_VIEWER = frozenset({Perm.HOME, Perm.COMMERCIAL, Perm.OPERATIONS, Perm.CUSTOMERS, Perm.TALENT})
_MEMBER = _VIEWER | {Perm.PEOPLE}
_MANAGER = _MEMBER | {
    Perm.INTELLIGENCE,
    Perm.PLATFORM,
    Perm.THEME_VIEW,
    Perm.THEME_DRAFT,
    Perm.AGENTS_VIEW,
    Perm.AGENTS_DELEGATE,
}

ROLE_PERMISSIONS = {
    Role.VIEWER: _VIEWER,
    Role.MEMBER: _MEMBER,
    Role.MANAGER: _MANAGER,
    Role.ADMIN: ALL_PERMISSIONS,
    Role.OWNER: ALL_PERMISSIONS,
}


@dataclass(frozen=True)
class Feature:
    key: str
    label: object
    benefit: object
    plan: str = Plan.EVOLVE
    # PnM Talent membership is a separate entitlement that no SaaS plan unlocks.
    membership: bool = False


FEATURES = {
    feature.key: feature
    for feature in [
        Feature("platform.core", _("Platform"), _("The shared workspace for every team.")),
        Feature("people.core", _("People records"), _("One trusted record for every employee.")),
        Feature(
            "people.advanced",
            _("Workforce operations"),
            _("Hire, onboard, schedule and track time in one connected flow."),
            Plan.ELITE,
        ),
        Feature(
            "commercial.core",
            _("Sales and invoicing"),
            _("Move from lead to quote to paid invoice."),
        ),
        Feature(
            "commercial.advanced",
            _("Projects and purchasing"),
            _("Control project margins, suppliers and purchase approvals."),
            Plan.ELITE,
        ),
        Feature("operations.core", _("Inventory"), _("Know what you have and where it is.")),
        Feature(
            "operations.advanced",
            _("Field operations"),
            _("Plan, dispatch and prove work in the field."),
            Plan.ELITE,
        ),
        Feature("customers.portal", _("Customer portal"), _("Let customers help themselves.")),
        Feature(
            "automation.core",
            _("Automation"),
            _("Automate follow-ups, forms and approvals."),
            Plan.ELITE,
        ),
        Feature(
            "agents.core",
            _("AI agents"),
            _("Delegate outcomes to agents that ask before they act."),
            Plan.ELITE,
        ),
        Feature(
            "intelligence.advanced",
            _("Analytics and optimization"),
            _("Compare scenarios and trace every metric to its records."),
            Plan.ENTERPRISE,
        ),
        Feature(
            "integrations.core",
            _("Integrations"),
            _("Connect the tools you already use, with scoped access."),
            Plan.ENTERPRISE,
        ),
        Feature(
            "talent.membership",
            _("PnM Talent membership"),
            _("A separate individual membership for profiles, groups and events."),
            membership=True,
        ),
    ]
}
