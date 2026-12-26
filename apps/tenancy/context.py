from contextlib import contextmanager
from contextvars import ContextVar

_current: ContextVar[int | None] = ContextVar("organization_id", default=None)


class TenantContextMissing(RuntimeError):
    """Tenant data was requested with no active organization."""


class CrossTenantWrite(RuntimeError):
    """A record was about to be saved into an organization other than the active one."""


def current_organization_id():
    return _current.get()


@contextmanager
def tenant_context(organization):
    token = _current.set(organization.pk if organization else None)
    try:
        yield
    finally:
        _current.reset(token)
