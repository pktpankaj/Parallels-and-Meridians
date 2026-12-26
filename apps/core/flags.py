"""Operational switches. Flags control rollout and safety, never permission or plan access."""

from dataclasses import dataclass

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


def set_flag(actor, key, enabled):
    from .models import FlagOverride

    if key not in FLAGS:
        raise DomainError("That switch does not exist.", "not_found")
    override, _created = FlagOverride.objects.update_or_create(
        organization=actor.organization, key=key, defaults={"enabled": enabled}
    )
    actor.record("platform.flag.changed", metadata={"flag": key, "enabled": enabled})
    return override
