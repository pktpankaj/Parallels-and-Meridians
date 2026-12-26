"""Governed execution of agent runs.

Rules enforced here, on the server, for every caller:
- An agent can only use actions on its allowlist, with the live authority of the person who
  delegated the work. Losing the role or the plan stops the run.
- A consequential step waits for an authorized person, who sees the exact change first.
- Each step and its result commit in one transaction under a row lock, so a duplicate delivery
  or a worker crash cannot apply a step twice.
"""

import logging
import uuid

from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.translation import get_language, override
from django.utils.translation import gettext as _

from apps.access.catalogue import Perm
from apps.access.policy import access_for
from apps.core import flags
from apps.core.context import request_id_var
from apps.core.errors import AccessDenied, ConflictError, DomainError

from . import dispatch
from .models import AgentRun, AgentStep
from .registry import ACTIONS, AGENTS, GOALS, Actor, resolve_input, validated

logger = logging.getLogger(__name__)

FEATURE = "agents.core"
Run, Step = AgentRun.Status, AgentStep.Status


def _require_execution_enabled(organization):
    if not flags.is_enabled("agents.execution", organization):
        raise ConflictError(_("Agent execution is switched off for this organization."))


def _queue(run):
    """Mark the run as ready for a worker. Call inside the transaction that made it so."""
    run.status = Run.QUEUED
    run.request_id = request_id_var.get() or run.request_id
    run.dispatched_at, run.dispatch_attempts, run.dispatch_error = None, 0, ""
    run.dispatch_generation += 1
    run.save()
    dispatch.publish_after_commit(run)


def _finish(run, status, error=""):
    run.status, run.error, run.finished_at = status, error, timezone.now()
    run.save()
    run.steps.filter(status__in=[Step.PENDING, Step.AWAITING_APPROVAL, Step.APPROVED]).update(
        status=Step.SKIPPED
    )


def _stopped_status(run, otherwise):
    """A run that already changed something is partly completed, not simply failed."""
    changed = any(
        step.status == Step.SUCCEEDED and step.action.risk != "read" for step in run.steps.all()
    )
    return Run.PARTIAL if changed else otherwise


def plan(access, goal_key, data):
    """Validate a goal and return its steps without saving or executing anything."""
    access.require(Perm.AGENTS_DELEGATE, FEATURE)
    goal = GOALS.get(goal_key)
    if goal is None:
        raise DomainError(_("That goal does not exist."), "not_found")
    values = validated(goal.input_serializer, data)
    steps = goal.planner(values)
    if not steps:
        raise ValueError(f"The planner for {goal.key} returned no steps.")
    allowed = AGENTS[goal.agent].tools
    for step in steps:
        if step.action not in allowed:
            raise AccessDenied(_("The plan uses a tool this agent is not allowed to use."))
        action = ACTIONS[step.action]
        # Consequential steps are authorized by their approver, everything else by the delegator.
        if not action.needs_approval:
            access.require(action.permission, action.feature)
    return goal, values, steps


def start(access, goal_key, data, idempotency_key):
    goal, values, steps = plan(access, goal_key, data)
    _require_execution_enabled(access.organization)
    if not idempotency_key or len(idempotency_key) > 64:
        raise DomainError(_("A request key of up to 64 characters is required."))
    existing = AgentRun.objects.filter(idempotency_key=idempotency_key).first()
    if existing:
        return _same_request(existing, access, goal, values), False
    try:
        with transaction.atomic():
            run = AgentRun.objects.create(
                agent_key=goal.agent,
                goal_key=goal.key,
                goal_input=values,
                delegated_by=access.user,
                language=get_language() or "en",
                idempotency_key=idempotency_key,
            )
            AgentStep.objects.bulk_create(
                AgentStep(run=run, position=index, action_key=step.action, input=step.input)
                for index, step in enumerate(steps)
            )
            Actor(access).record("agents.run.delegated", run, {"goal": goal.key, "input": values})
            _queue(run)
    except IntegrityError:
        existing = AgentRun.objects.get(idempotency_key=idempotency_key)
        return _same_request(existing, access, goal, values), False
    return run, True


def _same_request(run, access, goal, values):
    same = (run.goal_key, run.goal_input, run.delegated_by_id) == (
        goal.key,
        values,
        access.user.pk,
    )
    if not same:
        raise ConflictError(_("This request key was already used for different work."))
    return run


def advance(run_pk):
    """Run steps until the work finishes or needs a person. Safe to call more than once."""
    language = AgentRun.objects.values_list("language", flat=True).get(pk=run_pk)
    token = request_id_var.set(request_id_var.get())
    try:
        with override(language):
            while _advance_one(run_pk):
                pass
    finally:
        request_id_var.reset(token)


@transaction.atomic
def _advance_one(run_pk):
    run = AgentRun.objects.select_for_update().select_related("organization").get(pk=run_pk)
    if run.status not in (Run.QUEUED, Run.RUNNING):
        return False
    # Read under the lock, so events carry the request that caused this part of the work, also
    # when the message was replayed by the scheduler.
    if run.request_id:
        request_id_var.set(run.request_id)

    access = access_for(run.delegated_by, run.organization) if run.delegated_by_id else None
    try:
        if access is None:
            raise AccessDenied(_("The person who delegated this work no longer has access."))
        access.require(Perm.AGENTS_DELEGATE, FEATURE)
        _require_execution_enabled(run.organization)
    except DomainError as exc:
        return _stop(run, None, access, exc)

    actor = Actor(access, agent_key=run.agent_key)
    steps = list(run.steps.all())
    step = next((s for s in steps if s.status in (Step.PENDING, Step.APPROVED)), None)
    if step is None:
        _finish(run, Run.COMPLETED)
        actor.record("agents.run.completed", run)
        return False

    action = ACTIONS.get(step.action_key)
    try:
        if action is None or step.action_key not in AGENTS[run.agent_key].tools:
            raise AccessDenied(_("The plan uses a tool this agent is not allowed to use."))
        results = {s.position: s.result for s in steps if s.status == Step.SUCCEEDED}
        data = action.validate(resolve_input(step.input, results))
        if action.needs_approval:
            if step.status != Step.APPROVED:
                return _pause_for_approval(run, step, action, actor, data)
            _require_approver(step, action, run.organization)
        else:
            access.require(action.permission, action.feature)
        with transaction.atomic():
            result = action.handler(actor, data)
    except DomainError as exc:
        return _stop(run, step, access, exc)
    except Exception:
        logger.exception("Agent step failed: run=%s step=%s", run.public_id, step.position)
        return _stop(run, step, access, DomainError(_("Something went wrong in this step.")))

    step.status, step.result, step.error = Step.SUCCEEDED, result, ""
    step.attempts += 1
    step.finished_at = timezone.now()
    step.save()
    run.status = Run.RUNNING
    run.save(update_fields=["status", "updated_at"])
    actor.record(
        "agents.step.succeeded", run, {"step": step.position + 1, "action": step.action_key}
    )
    return True


def _pause_for_approval(run, step, action, actor, data):
    step.preview, step.preview_id = action.preview(actor, data), uuid.uuid4()
    step.status = Step.AWAITING_APPROVAL
    step.save()
    run.status = Run.AWAITING_APPROVAL
    run.save(update_fields=["status", "updated_at"])
    actor.record(
        "agents.approval.requested", run, {"step": step.position + 1, "action": step.action_key}
    )
    return False


def _require_approver(step, action, organization):
    approver = access_for(step.decided_by, organization) if step.decided_by_id else None
    if approver is None:
        raise AccessDenied(_("The person who approved this step no longer has access."))
    approver.require(Perm.AGENTS_APPROVE)
    approver.require(action.permission, action.feature)


def _stop(run, step, access, exc):
    if step is not None:
        step.status, step.error = Step.FAILED, str(exc.message)
        step.attempts += 1
        step.finished_at = timezone.now()
        step.save()
    _finish(run, _stopped_status(run, Run.FAILED), str(exc.message))
    from apps.core import audit

    audit.record(
        "agents.run.failed",
        organization=run.organization,
        user=run.delegated_by,
        agent_key=run.agent_key,
        target=(run._meta.label_lower, run.public_id),
        metadata={
            "step": step.position + 1 if step else None,
            "code": exc.code,
            "reason": str(exc.message),
        },
    )
    return False


def _locked(run):
    return AgentRun.objects.select_for_update().get(pk=run.pk)


@transaction.atomic
def decide(access, run, position, preview_id, *, approve, note=""):
    """Record a decision about the exact preview the person saw."""
    access.require(Perm.AGENTS_APPROVE, FEATURE)
    run = _locked(run)
    step = run.steps.filter(position=position).first()
    if run.status != Run.AWAITING_APPROVAL or step is None or step.status != Step.AWAITING_APPROVAL:
        raise ConflictError(_("This approval was already decided."))
    if not preview_id or str(preview_id) != str(step.preview_id):
        raise ConflictError(
            _("The proposed change was updated after you opened it. Review it again."),
            "stale_preview",
        )
    access.require(step.action.permission, step.action.feature)
    access.require(step.action.view_permission)
    if approve:
        _require_execution_enabled(access.organization)
    step.decided_by, step.decided_at, step.decision_note = access.user, timezone.now(), note[:500]
    step.status = Step.APPROVED if approve else Step.REJECTED
    step.save()
    Actor(access).record(
        "agents.approval.approved" if approve else "agents.approval.rejected",
        run,
        {"step": step.position + 1, "action": step.action_key, "note": step.decision_note},
    )
    if approve:
        _queue(run)
    else:
        _finish(run, _stopped_status(run, Run.CANCELLED), _("A person rejected the change."))
    return run


def _require_controller(access, run):
    """The delegator controls their own run. Approvers can step in on any run."""
    access.require(Perm.AGENTS_DELEGATE, FEATURE)
    if run.delegated_by_id != access.user.pk:
        access.require(Perm.AGENTS_APPROVE)


@transaction.atomic
def cancel(access, run):
    _require_controller(access, run)
    run = _locked(run)
    if not run.is_active:
        raise ConflictError(_("This run has already finished."))
    _finish(run, _stopped_status(run, Run.CANCELLED), _("A person stopped this run."))
    Actor(access).record("agents.run.cancelled", run)
    return run


@transaction.atomic
def retry(access, run):
    _require_controller(access, run)
    _require_execution_enabled(access.organization)
    run = _locked(run)
    if not run.can_retry:
        raise ConflictError(_("Only a failed step can be retried."))
    # A retried consequential step needs a fresh approval, because the facts may have changed.
    run.steps.filter(status__in=[Step.FAILED, Step.SKIPPED]).update(
        status=Step.PENDING,
        error="",
        preview=[],
        preview_id=None,
        decided_by=None,
        decided_at=None,
        finished_at=None,
    )
    run.error, run.finished_at = "", None
    _queue(run)
    Actor(access).record("agents.run.retried", run)
    return run
