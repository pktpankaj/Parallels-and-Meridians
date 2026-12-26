"""Durable hand-over of committed runs to the task queue.

The run row is the outbox. It commits in the same transaction as the work it describes, with
`dispatched_at` empty. Publishing happens after commit and may fail without losing anything: the
scheduled sweep publishes whatever is still waiting. A run can therefore be published more than
once, which is safe because `runtime.advance` applies each step once under a row lock.
"""

import logging
from datetime import timedelta

from django.db import transaction
from django.db.models import F, Q
from django.utils import timezone

from .models import AgentRun

logger = logging.getLogger(__name__)

# Leaves time for the request that saved the run to publish it itself.
GRACE = timedelta(seconds=10)
# Longer than CELERY_TASK_TIME_LIMIT, so a slow step is not mistaken for a lost message.
STALLED_AFTER = timedelta(minutes=6)
BATCH = 500


def publish_after_commit(run):
    args = run.pk, run.organization_id, run.dispatch_generation
    transaction.on_commit(lambda: publish(*args), robust=True)


def publish(run_pk, organization_pk, generation):
    """Try once and record the outcome. Never raises for a queue failure.

    The run may be queued again while this is in progress, for example by an approval. The
    outcome then belongs to a finished hand-over and must not touch the current one.
    """
    from .tasks import advance_run

    row = AgentRun.all_tenants.filter(pk=run_pk, dispatch_generation=generation)
    try:
        advance_run.delay(run_pk, organization_pk)
    except Exception as exc:  # Any transport may raise its own type. The run stays saved.
        logger.exception("Agent run %s was saved but could not be queued.", run_pk)
        row.update(dispatch_attempts=F("dispatch_attempts") + 1, dispatch_error=type(exc).__name__)
        return False
    row.update(
        dispatched_at=timezone.now(),
        dispatch_attempts=F("dispatch_attempts") + 1,
        dispatch_error="",
    )
    return True


def waiting(now=None):
    """Runs that were never queued, or whose message was lost."""
    now = now or timezone.now()
    stalled = now - STALLED_AFTER
    return AgentRun.all_tenants.filter(
        Q(dispatched_at__isnull=True, updated_at__lt=now - GRACE)
        | Q(dispatched_at__lt=stalled, updated_at__lt=stalled),
        status__in=[AgentRun.Status.QUEUED, AgentRun.Status.RUNNING],
    )


def sweep():
    """Publish everything that is waiting. Stops at the first failure: the queue is still down."""
    published = 0
    runs = waiting().order_by("pk").values_list("pk", "organization_id", "dispatch_generation")
    for run in list(runs[:BATCH]):
        if not publish(*run):
            break
        published += 1
    if published:
        logger.warning("Requeued %s waiting agent runs.", published)
    return published
