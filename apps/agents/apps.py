from django.apps import AppConfig
from django.utils.module_loading import autodiscover_modules

from apps.core import health


def _agent_runs():
    from . import dispatch

    # Deliberately no count: tenant administrators see this and it spans organizations.
    if dispatch.waiting().exists():
        return health.WARN, "Some saved runs are waiting for the task queue"
    return health.OK, "No saved run is waiting for the queue"


class AgentsConfig(AppConfig):
    name = "apps.agents"
    label = "agents"

    def ready(self):
        # Each module declares its governed actions and goals in <app>/actions.py.
        autodiscover_modules("actions")
        health.CHECKS["agent_runs"] = _agent_runs
