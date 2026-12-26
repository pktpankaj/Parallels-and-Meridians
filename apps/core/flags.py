"""Operational switches. Flags control rollout and safety, never permission or plan access."""

from dataclasses import dataclass

from django.db import transaction
from django.utils.translation import gettext_lazy as _

from .errors import DomainError


@dataclass(frozen=True)
class Flag:
    key: str
    label: object
    description: object
    default: bool


FLAGS = {
    flag.key: flag
    for flag in [
        Flag(
            "agents.execution",
            _("Agent execution"),
            _("Kill switch. Turning it off stops every agent run before its next step."),
            True,
        ),
        Flag(
            "design.tenant_theme",
            _("Organization theme"),
            _("Show the published organization theme. Off means the standard brand theme."),
            True,
        ),
    ]
}


def is_enabled(key, organization):
    from .models import FlagOverride

    override = FlagOverride.all_tenants.filter(organization=organization, key=key).first()
    return override.enabled if override else FLAGS[key].default


@transaction.atomic
def set_flag(actor, key, enabled):
    """Change a switch and record it. Both are saved or neither is."""
    from apps.tenancy.models import Organization

    from .models import FlagOverride

    if key not in FLAGS:
        raise DomainError("That switch does not exist.", "not_found")
    # One change at a time per organization, so the audited "before" value is always true.
    Organization.objects.select_for_update().get(pk=actor.organization.pk)
    before = is_enabled(key, actor.organization)
    override, _created = FlagOverride.objects.update_or_create(
        organization=actor.organization, key=key, defaults={"enabled": enabled}
    )
    actor.record(
        "platform.flag.changed", metadata={"flag": key, "before": before, "enabled": enabled}
    )
    return override
