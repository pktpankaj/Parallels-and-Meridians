from django.apps import AppConfig
from django.utils.module_loading import autodiscover_modules


class AgentsConfig(AppConfig):
    name = "apps.agents"
    label = "agents"

    def ready(self):
        # Each module declares its governed actions and goals in <app>/actions.py.
        autodiscover_modules("actions")
