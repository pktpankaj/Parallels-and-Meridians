import os

from celery import Celery
from celery.signals import beat_embedded_init

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

app = Celery("parallels_meridians")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


@beat_embedded_init.connect
def set_up_django(**kwargs):
    """`worker -B` may start the scheduler in a new interpreter, where Django is not set up.

    Without this its heartbeat is never connected and readiness reports a dead scheduler.
    """
    import django

    django.setup()
