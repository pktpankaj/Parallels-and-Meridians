class DomainError(Exception):
    """An expected business failure whose message is safe to show to the user."""

    code = "invalid"
    status = 400

    def __init__(self, message, code=None, fields=None):
        super().__init__(message)
        self.message = message
        self.fields = fields or {}  # Input name to message, so forms can point at the problem.
        if code:
            self.code = code


class ConflictError(DomainError):
    code = "conflict"
    status = 409


class AccessDenied(DomainError):
    code = "permission_denied"
    status = 403


class FeatureLocked(AccessDenied):
    code = "entitlement_locked"
