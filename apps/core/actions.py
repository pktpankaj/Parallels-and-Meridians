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
    register_action,
    register_agent,
    register_goal,
)

from . import flags, health


class EmptyInput(serializers.Serializer):
    pass


class FlagInput(serializers.Serializer):
    flag = serializers.ChoiceField(choices=[(key, key) for key in flags.FLAGS])
    enabled = serializers.BooleanField()


def _diagnose(actor, data):
    checks = health.run_checks()
    failed = [check["name"] for check in checks if check["state"] == health.FAIL]
    warned = [check["name"] for check in checks if check["state"] == health.WARN]
    return {
        "checks": checks,
        "passed": not failed,
        "summary": _t("%(ok)d healthy, %(warned)d warnings, %(failed)d failed.")
        % {
            "ok": len(checks) - len(failed) - len(warned),
            "warned": len(warned),
            "failed": len(failed),
        },
        "link": {"route": "diagnostics", "label": "Developer diagnostics"},
    }


def _project_diagnostics(access, result):
    if access.can(Perm.OPERATOR) or "checks" not in result:
        return result
    return result | {"checks": health.tenant_view(result["checks"])}


def _set_flag(actor, data):
    flags.set_flag(actor, data["flag"], data["enabled"])
    return {"flag": data["flag"], "enabled": data["enabled"]}


def _preview_flag(actor, data):
    before = flags.is_enabled(data["flag"], actor.organization)
    return [{"field": data["flag"], "before": before, "after": data["enabled"]}]


register_action(
    Action(
        key="platform.diagnostics.run",
        module="M01",
        label=_("Check platform health"),
        permission=Perm.DIAGNOSTICS,
        risk=Risk.READ,
        input_serializer=EmptyInput,
        handler=_diagnose,
        project=_project_diagnostics,
    )
)
register_action(
    Action(
        key="platform.flag.set",
        module="M01",
        label=_("Change an operational switch"),
        permission=Perm.FLAGS,
        risk=Risk.CONSEQUENTIAL,
        input_serializer=FlagInput,
        handler=_set_flag,
        preview=_preview_flag,
    )
)
register_agent(
    AgentDefinition(
        key="platform-sentinel",
        name=_("Platform Sentinel"),
        purpose=_("Checks the services this workspace depends on. It cannot change anything."),
        tools=("platform.diagnostics.run",),
    )
)
register_goal(
    Goal(
        key="platform.health_review",
        agent="platform-sentinel",
        label=_("Review platform health"),
        outcome=_("A recorded check of the database, cache and task queue."),
        input_serializer=EmptyInput,
        planner=lambda data: [PlannedStep("platform.diagnostics.run", {})],
    )
)
