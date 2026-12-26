"""M01's governed domain actions, usable by people and by agents through one contract."""

from django.utils.translation import gettext as _t
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.access.catalogue import Perm
from apps.agents.registry import (
    Action,
    AgentDefinition,
    Goal,
    PlannedStep,
    Risk,
    from_step,
    register_action,
    register_agent,
    register_goal,
)

from . import color, services
from .models import Density


class HexField(serializers.CharField):
    def to_internal_value(self, data):
        try:
            return color.normalize(super().to_internal_value(data))
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from None


class AccentInput(serializers.Serializer):
    accent = HexField(label=_("Brand colour"), max_length=7)


class ThemeInput(AccentInput):
    density = serializers.ChoiceField(
        label=_("Density"), choices=Density.choices, default=Density.COMFORTABLE
    )


class VersionInput(serializers.Serializer):
    version = serializers.UUIDField()


def _audit(actor, data):
    result = color.audit(data["accent"])
    result["suggested"] = color.suggest(data["accent"])
    failed = sum(not check["passed"] for check in result["checks"])
    result["summary"] = (
        _t("All contrast checks pass.")
        if not failed
        else _t("Failed contrast checks: %(count)d. Suggested accent: %(accent)s.")
        % {"count": failed, "accent": result["suggested"]}
    )
    return result


def _version_result(version, summary):
    return {
        "version": str(version.public_id),
        "number": version.number,
        "accent": version.accent,
        "summary": summary % {"number": version.number, "accent": version.accent},
        "link": {"route": "design-studio", "label": "Design system studio"},
    }


def _draft(actor, data):
    version = services.create_draft(actor, **data)
    return _version_result(version, _t("Draft v%(number)d created with accent %(accent)s."))


def _publish(actor, data):
    version = services.publish(actor, services.get_version(data["version"]))
    return _version_result(version, _t("Theme v%(number)d is live."))


def _restore(actor, data):
    version = services.restore(actor, services.get_version(data["version"]))
    return _version_result(version, _t("Theme v%(number)d is live again."))


def _preview_change(actor, data):
    version = services.get_version(data["version"])
    current = services.live_version(actor.organization)
    before_accent = current.accent if current else color.BRAND_ACCENT
    before_density = current.density if current else Density.COMFORTABLE
    return [
        {"field": _t("Brand colour"), "before": before_accent, "after": version.accent},
        {
            "field": _t("Density"),
            "before": str(Density(before_density).label),
            "after": str(Density(version.density).label),
        },
    ]


register_action(
    Action(
        key="design.contrast.audit",
        module="M01",
        label=_("Check colour contrast"),
        permission=Perm.THEME_VIEW,
        risk=Risk.READ,
        input_serializer=AccentInput,
        handler=_audit,
    )
)
register_action(
    Action(
        key="design.theme.draft",
        module="M01",
        label=_("Create a draft theme"),
        permission=Perm.THEME_DRAFT,
        view_permission=Perm.THEME_VIEW,
        risk=Risk.DRAFT,
        input_serializer=ThemeInput,
        handler=_draft,
    )
)
register_action(
    Action(
        key="design.theme.publish",
        module="M01",
        label=_("Publish the theme to everyone"),
        permission=Perm.THEME_PUBLISH,
        view_permission=Perm.THEME_VIEW,
        risk=Risk.CONSEQUENTIAL,
        input_serializer=VersionInput,
        handler=_publish,
        preview=_preview_change,
    )
)
register_action(
    Action(
        key="design.theme.restore",
        module="M01",
        label=_("Restore an earlier theme"),
        permission=Perm.THEME_PUBLISH,
        view_permission=Perm.THEME_VIEW,
        risk=Risk.CONSEQUENTIAL,
        input_serializer=VersionInput,
        handler=_restore,
        preview=_preview_change,
    )
)


def _plan_brand_refresh(data):
    return [
        PlannedStep("design.contrast.audit", {"accent": data["accent"]}),
        PlannedStep(
            "design.theme.draft",
            {"accent": from_step(0, "suggested"), "density": data["density"]},
        ),
        PlannedStep("design.theme.publish", {"version": from_step(1, "version")}),
    ]


register_agent(
    AgentDefinition(
        key="brand-steward",
        name=_("Brand Steward"),
        purpose=_("Turns a brand colour into an accessible theme for the whole organization."),
        tools=("design.contrast.audit", "design.theme.draft", "design.theme.publish"),
    )
)
register_goal(
    Goal(
        key="design.refresh_brand",
        agent="brand-steward",
        label=_("Refresh our brand colour"),
        outcome=_("Your colour, adjusted if needed to stay readable, live for everyone."),
        input_serializer=ThemeInput,
        planner=_plan_brand_refresh,
    )
)
