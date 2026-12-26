from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.tenancy.context import tenant_context
from apps.tenancy.models import Organization

from . import runtime
from .models import AgentRun

STALLED_AFTER = timedelta(minutes=5)


@shared_task
def advance_run(run_pk, organization_pk):
    with tenant_context(Organization.objects.get(pk=organization_pk)):
        runtime.advance(run_pk)


@shared_task
def resume_stalled_runs():
    """Requeue runs whose message was lost, for example when the broker was down."""
    stalled = AgentRun.all_tenants.filter(
        status__in=[AgentRun.Status.QUEUED, AgentRun.Status.RUNNING],
        updated_at__lt=timezone.now() - STALLED_AFTER,
    ).values_list("pk", "organization_id")[:500]
    for run_pk, organization_pk in stalled:
        advance_run.delay(run_pk, organization_pk)
