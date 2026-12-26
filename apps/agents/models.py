import uuid

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.tenancy.models import TenantModel

from .registry import ACTIONS, AGENTS, GOALS


class AgentRun(TenantModel):
    class Status(models.TextChoices):
        QUEUED = "queued", _("Queued")
        RUNNING = "running", _("Running")
        AWAITING_APPROVAL = "awaiting_approval", _("Awaiting approval")
        COMPLETED = "completed", _("Completed")
        PARTIAL = "partial", _("Partly completed")
        FAILED = "failed", _("Failed")
        CANCELLED = "cancelled", _("Cancelled")

    ACTIVE = (Status.QUEUED, Status.RUNNING, Status.AWAITING_APPROVAL)

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    agent_key = models.CharField(max_length=80)
    goal_key = models.CharField(max_length=100)
    goal_input = models.JSONField(default=dict)
    delegated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+"
    )
    status = models.CharField(max_length=20, choices=Status, default=Status.QUEUED)
    # Results and errors are written in the language of the person who delegated the work.
    language = models.CharField(max_length=10, default="en")
    idempotency_key = models.CharField(max_length=64)
    # The request that last queued this run. Background audit events and logs carry it.
    request_id = models.CharField(max_length=64, blank=True)
    # Empty until the queue has accepted the run. See dispatch.py.
    dispatched_at = models.DateTimeField(null=True)
    # Counts hand-overs to the queue. A late publisher may only report on its own hand-over.
    dispatch_generation = models.PositiveIntegerField(default=0)
    dispatch_attempts = models.PositiveIntegerField(default=0)
    dispatch_error = models.CharField(max_length=100, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    finished_at = models.DateTimeField(null=True)

    class Meta(TenantModel.Meta):
        ordering = ["-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "idempotency_key"], name="run_idempotency_per_org"
            )
        ]
        indexes = [
            models.Index(fields=["organization", "status", "-id"], name="run_org_status"),
            models.Index(fields=["status", "updated_at"], name="run_stalled"),
        ]

    def __str__(self):
        return f"{self.goal_key} ({self.status})"

    @property
    def agent(self):
        return AGENTS.get(self.agent_key)

    @property
    def goal(self):
        return GOALS.get(self.goal_key)

    @property
    def is_active(self):
        return self.status in self.ACTIVE

    @property
    def waiting_for_queue(self):
        return (
            self.status == self.Status.QUEUED
            and self.dispatched_at is None
            and bool(self.dispatch_error)
        )

    @property
    def can_retry(self):
        return self.status in (self.Status.FAILED, self.Status.PARTIAL) and any(
            step.status == AgentStep.Status.FAILED for step in self.steps.all()
        )


class AgentStep(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("Planned")
        AWAITING_APPROVAL = "awaiting_approval", _("Awaiting approval")
        APPROVED = "approved", _("Approved")
        SUCCEEDED = "succeeded", _("Done")
        FAILED = "failed", _("Failed")
        REJECTED = "rejected", _("Rejected")
        SKIPPED = "skipped", _("Not run")

    run = models.ForeignKey(AgentRun, on_delete=models.CASCADE, related_name="steps")
    position = models.PositiveSmallIntegerField()
    action_key = models.CharField(max_length=100)
    input = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=Status, default=Status.PENDING)
    preview = models.JSONField(default=list)
    # New for every preview, even an identical one. A decision must name the one it is about.
    preview_id = models.UUIDField(null=True)
    result = models.JSONField(default=dict)
    error = models.TextField(blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+"
    )
    decided_at = models.DateTimeField(null=True)
    decision_note = models.CharField(max_length=500, blank=True)
    finished_at = models.DateTimeField(null=True)

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["run", "position"], name="step_position_per_run")
        ]

    def __str__(self):
        return f"{self.position}: {self.action_key}"

    @property
    def action(self):
        return ACTIONS.get(self.action_key)
