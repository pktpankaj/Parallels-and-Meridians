import re

from .context import request_id_var
from .models import AuditEvent

_SENSITIVE = re.compile(r"passw|secret|token|credential|api_?key|authorization|cookie", re.I)


def redact(value):
    if isinstance(value, dict):
        return {
            key: "[redacted]" if _SENSITIVE.search(str(key)) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list | tuple):
        return [redact(item) for item in value]
    return value


def record(action, *, organization=None, user=None, agent_key="", target=None, metadata=None):
    """Write one audit event. `target` is a (type, id) pair."""
    if agent_key:
        kind = AuditEvent.Actor.AGENT
    else:
        kind = AuditEvent.Actor.HUMAN if user else AuditEvent.Actor.SYSTEM
    target_type, target_id = target or ("", "")
    return AuditEvent.objects.create(
        organization=organization,
        actor_kind=kind,
        user=user,
        agent_key=agent_key,
        action=action,
        target_type=target_type,
        target_id=str(target_id),
        metadata=redact(metadata or {}),
        request_id=request_id_var.get(),
    )
