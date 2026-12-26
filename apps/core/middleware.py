import re
import uuid

from .context import request_id_var

_SAFE_ID = re.compile(r"[A-Za-z0-9_-]{8,64}")


class RequestIdMiddleware:
    """Give every request an ID that appears in logs, audit rows, API errors and the response."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        supplied = request.headers.get("X-Request-ID", "")
        request.request_id = supplied if _SAFE_ID.fullmatch(supplied) else uuid.uuid4().hex
        token = request_id_var.set(request.request_id)
        try:
            response = self.get_response(request)
        finally:
            request_id_var.reset(token)
        response["X-Request-ID"] = request.request_id
        return response


class ContentSecurityPolicyMiddleware:
    STRICT = (
        "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
        "connect-src 'self'; frame-src 'self'; frame-ancestors 'self'; object-src 'none'; "
        "base-uri 'none'; form-action 'self'"
    )
    # Django Unfold ships Alpine.js, which evaluates expressions and sets inline styles.
    ADMIN = STRICT.replace(
        "script-src 'self'", "script-src 'self' 'unsafe-inline' 'unsafe-eval'"
    ).replace("style-src 'self'", "style-src 'self' 'unsafe-inline'")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        policy = self.ADMIN if request.path.startswith("/admin/") else self.STRICT
        response.headers.setdefault("Content-Security-Policy", policy)
        return response
