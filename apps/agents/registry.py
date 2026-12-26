"""Contracts between domain modules and whoever does the work, person or agent.

A module declares an `Action`: a typed, permission-checked business operation. People call it
through screens and APIs. Agents call the same action through a run, where consequential steps
stop for human approval.

A `Goal` turns an outcome into planned steps. Planners here are deterministic. M30 can register
model-backed planners behind the same signature: whatever plans the work, only registered
actions on the agent's allowlist can execute.
"""

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from django.db import transaction
from rest_framework import serializers

from apps.access.policy import Access
from apps.core import audit
from apps.core.errors import DomainError


class Risk(StrEnum):
    READ = "read"
    DRAFT = "draft"
    CONSEQUENTIAL = "consequential"


@dataclass(frozen=True)
class Actor:
    """Who is acting, and on whose authority."""

    access: Access
    agent_key: str = ""

    @property
    def user(self):
        return self.access.user

    @property
    def organization(self):
        return self.access.organization

    def record(self, action, target=None, metadata=None):
        pair = (target._meta.label_lower, target.public_id) if target is not None else None
        return audit.record(
            action,
            organization=self.organization,
            user=self.user,
            agent_key=self.agent_key,
            target=pair,
            metadata=metadata,
        )


@dataclass(frozen=True)
class Action:
    key: str
    module: str
    label: object
    permission: str
    risk: Risk
    input_serializer: type[serializers.Serializer]
    # Handlers run inside a transaction. One that calls an external system must hand the call to
    # an idempotent outbox, because a retried step runs its handler again.
    handler: Callable[[Actor, dict], dict]
    preview: Callable[[Actor, dict], list] | None = None
    feature: str | None = None
    # Who may read the step's preview, result and error afterwards. Default: who may run it.
    view_permission: str = ""
    # Narrows a stored result to what this viewer may see.
    project: Callable[[Access, dict], dict] | None = None

    def __post_init__(self):
        if not self.view_permission:
            object.__setattr__(self, "view_permission", self.permission)

    @property
    def needs_approval(self):
        return self.risk == Risk.CONSEQUENTIAL

    def validate(self, data):
        return validated(self.input_serializer, data)


@dataclass(frozen=True)
class PlannedStep:
    action: str
    input: dict


@dataclass(frozen=True)
class AgentDefinition:
    key: str
    name: object
    purpose: object
    tools: tuple[str, ...]


@dataclass(frozen=True)
class Goal:
    key: str
    agent: str
    label: object
    outcome: object
    input_serializer: type[serializers.Serializer]
    planner: Callable[[dict], list[PlannedStep]]


ACTIONS: dict[str, Action] = {}
AGENTS: dict[str, AgentDefinition] = {}
GOALS: dict[str, Goal] = {}


def _register(store, item):
    if item.key in store:
        raise ValueError(f"{item.key} is already registered.")
    store[item.key] = item
    return item


def register_action(action):
    if action.needs_approval and action.preview is None:
        raise ValueError(f"{action.key} needs a preview, so approvers can see what will change.")
    return _register(ACTIONS, action)


def register_agent(agent):
    return _register(AGENTS, agent)


def register_goal(goal):
    return _register(GOALS, goal)


def from_step(position, field):
    """Reference an earlier step's result inside a plan."""
    return {"$step": position, "field": field}


def resolve_input(data, results):
    resolved = {}
    for name, value in data.items():
        if isinstance(value, dict) and "$step" in value:
            try:
                value = results[value["$step"]][value["field"]]
            except KeyError:
                raise DomainError("An earlier step did not produce the expected result.") from None
        resolved[name] = value
    return resolved


def validated(serializer_class, data):
    serializer = serializer_class(data=data)
    if not serializer.is_valid():
        fields = {
            name: " ".join(str(error) for error in errors)
            for name, errors in serializer.errors.items()
        }
        raise DomainError(" ".join(fields.values()), fields=fields)
    return dict(serializer.validated_data)


def execute(actor, action_key, data):
    """The manual path: a person runs an action directly, with the same checks as an agent."""
    action = ACTIONS[action_key]
    actor.access.require(action.permission, action.feature)
    with transaction.atomic():
        return action.handler(actor, action.validate(data))
