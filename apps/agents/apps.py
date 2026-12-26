from django.apps import AppConfig
from django.utils.module_loading import autodiscover_modules

from apps.core import health


def _agent_runs():
    from . import dispatch

    count = dispatch.waiting().count()
    if count:
        return health.WARN, f"Saved runs waiting for the task queue: {count}"
    return health.OK, "No saved run is waiting for the queue"


class AgentsConfig(AppConfig):
    name = "apps.agents"
    label = "agents"

    def ready(self):
        # Each module declares its governed actions and goals in <app>/actions.py.
        autodiscover_modules("actions")
        health.OPERATOR_CHECKS["agent_runs"] = _agent_runs
