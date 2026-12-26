"""Dependency checks shared by /readyz, the diagnostics screen and the diagnostics action."""

import platform
import subprocess
import time
import uuid

import django
from django.conf import settings
from django.core.cache import cache
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

SCHEDULED_TASK = "apps.agents.tasks.resume_stalled_runs"

OK, WARN, FAIL = "ok", "warning", "failed"


def _database():
    with connection.cursor() as cursor:
        if connection.vendor == "mysql":
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            supported = version.startswith("8.4.")
            return (OK if supported else WARN), f"MySQL {version}"
        cursor.execute("SELECT 1")
    return WARN, f"{connection.vendor}: local convenience only, MySQL 8.4 is the target"


def _migrations():
    executor = MigrationExecutor(connection)
    pending = executor.migration_plan(executor.loader.graph.leaf_nodes())
    return (FAIL, f"{len(pending)} not applied") if pending else (OK, "All applied")


def _cache():
    key = f"health:{uuid.uuid4().hex}"
    cache.set(key, "1", 10)
    if cache.get(key) != "1":
        return FAIL, "Write could not be read back"
    cache.delete(key)
    return (OK, "Redis") if settings.REDIS_URL else (WARN, "In-process cache, not shared")


def _broker():
    if settings.CELERY_TASK_ALWAYS_EAGER:
        return WARN, "Tasks run inline, no worker needed"
    from config.celery import app

    with app.connection_for_read() as conn:
        conn.ensure_connection(max_retries=1, interval_start=0, timeout=2)
    return OK, "Broker reachable"


def beat(process):
    cache.set(f"heartbeat:{process}", time.time(), 24 * 60 * 60)


def _heartbeat(process, limit):
    def check():
        if settings.CELERY_TASK_ALWAYS_EAGER:
            return WARN, "Not needed, tasks run inline"
        last = cache.get(f"heartbeat:{process}")
        if last is None:
            return FAIL, "No heartbeat received"
        age = max(0, round(time.time() - last))
        return (OK if age <= limit else FAIL), f"Last heartbeat {age} s ago"

    return check


CHECKS = {
    "database": _database,
    "migrations": _migrations,
    "cache": _cache,
    "task_queue": _broker,
    # Limits allow a few missed beats: workers report every 10 s, the scheduler every 15 s.
    "worker": _heartbeat("worker", 45),
    "scheduler": _heartbeat("scheduler", 60),
}


# Facts about every organization's work together. Never part of a probe or a tenant's page.
OPERATOR_CHECKS = {}


def tenant_view(checks):
    """What an organization may know about the shared platform: which part, and does it work."""
    return [{"name": c["name"], "state": c["state"]} for c in checks if c["name"] in CHECKS]


def run_checks(*, operator=False):
    results = []
    for name, check in (CHECKS | OPERATOR_CHECKS if operator else CHECKS).items():
        started = time.perf_counter()
        try:
            state, detail = check()
        except Exception as exc:  # A failing dependency is the result, not a crash.
            state, detail = FAIL, type(exc).__name__
        elapsed = round((time.perf_counter() - started) * 1000, 1)
        results.append({"name": name, "state": state, "detail": detail, "ms": elapsed})
    return results


def release():
    sha = settings.RELEASE_SHA
    if not sha and settings.DEBUG:
        try:
            sha = subprocess.run(
                ["git", "rev-parse", "--short", "HEAD"],  # noqa: S607
                cwd=settings.BASE_DIR,
                capture_output=True,
                text=True,
                timeout=2,
                check=True,
            ).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            sha = ""
    return {
        "release": sha or "not set",
        "python": platform.python_version(),
        "django": django.get_version(),
    }
