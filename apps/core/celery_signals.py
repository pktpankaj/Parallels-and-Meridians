"""Request correlation and heartbeats for background processes. Loaded by CoreConfig."""

import time

from celery.signals import (
    after_task_publish,
    before_task_publish,
    heartbeat_sent,
    task_postrun,
    task_prerun,
)

from . import health
from .context import request_id_var

HEARTBEAT_EVERY = 10
_last_worker_beat = 0.0
_tokens = {}


@before_task_publish.connect
def send_request_id(headers=None, **kwargs):
    if headers is not None and request_id_var.get():
        headers.setdefault("request_id", request_id_var.get())


@task_prerun.connect
def restore_request_id(task_id=None, task=None, **kwargs):
    # A scheduled task has no request, so its own ID links its log lines.
    request_id = getattr(task.request, "request_id", None) or request_id_var.get() or task_id
    _tokens[task_id] = request_id_var.set(request_id)


@task_postrun.connect
def clear_request_id(task_id=None, **kwargs):
    token = _tokens.pop(task_id, None)
    if token:
        request_id_var.reset(token)


@heartbeat_sent.connect
def worker_beat(**kwargs):
    global _last_worker_beat
    if time.monotonic() - _last_worker_beat >= HEARTBEAT_EVERY:
        health.beat("worker")
        _last_worker_beat = time.monotonic()


@after_task_publish.connect(sender=health.SCHEDULED_TASK)
def scheduler_beat(**kwargs):
    # Only the scheduler publishes this task, so publishing it proves the scheduler is alive.
    health.beat("scheduler")
