"""Request-scoped values that must follow the work, including into logs and audit rows."""

from contextvars import ContextVar

request_id_var: ContextVar[str] = ContextVar("request_id", default="")
