from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import BasePermission

from .intent import require_intent


class AccessPermission(BasePermission):
    """Deny by default. Views declare `required_permission` and optionally `required_feature`."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            raise NotAuthenticated
        access = getattr(request, "access", None)
        permission = getattr(view, "required_permission", None)
        if access is None or permission is None:
            return False
        require_intent(request)
        access.require(permission, getattr(view, "required_feature", None))
        return True
