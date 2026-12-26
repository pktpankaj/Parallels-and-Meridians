from .models import AgentRun, AgentStep


def runs_with_steps(runs):
    """Load runs and their steps in one statement, keyed by primary key.

    Two statements could straddle a worker's commit and return a run in one state with steps from
    another. `runs` must come from the tenant-scoped manager.
    """
    grouped = {}
    steps = AgentStep.objects.filter(run__in=runs).select_related("run__delegated_by", "decided_by")
    for step in steps.order_by("run_id", "position"):
        run, found = grouped.setdefault(step.run_id, (step.run, []))
        step.run = run
        found.append(step)
    for run, found in grouped.values():
        # What prefetch_related does, filled from the joined rows.
        queryset = run.steps.all()
        queryset._result_cache = found
        queryset._prefetch_done = True
        run._prefetched_objects_cache = {"steps": queryset}
    return {pk: run for pk, (run, _steps) in grouped.items()}


def run_with_steps(public_id):
    """One tenant-scoped run, or None."""
    return next(iter(runs_with_steps(AgentRun.objects.filter(public_id=public_id)).values()), None)


def pending_approvals():
    """Steps waiting for a decision, with their run, from a single statement."""
    return (
        AgentStep.objects.filter(
            status=AgentStep.Status.AWAITING_APPROVAL,
            run__in=AgentRun.objects.filter(status=AgentRun.Status.AWAITING_APPROVAL),
        )
        .select_related("run__delegated_by")
        .order_by("run_id")
    )
