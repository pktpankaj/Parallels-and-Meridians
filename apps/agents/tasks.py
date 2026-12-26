from celery import shared_task

from apps.tenancy.context import tenant_context
from apps.tenancy.models import Organization

from . import dispatch, runtime


@shared_task
def advance_run(run_pk, organization_pk):
    with tenant_context(Organization.objects.get(pk=organization_pk)):
        runtime.advance(run_pk)


@shared_task
def resume_stalled_runs():
    dispatch.sweep()
