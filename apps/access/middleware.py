from apps.tenancy.context import tenant_context
from apps.tenancy.models import Membership

from .catalogue import Perm, Plan, Role
from .policy import Access, Preview

ORGANIZATION_KEY = "active_organization"
PREVIEW_KEY = "access_preview"


class AccessMiddleware:
    """Resolve the active organization from live memberships on every request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.access = None
        request.memberships = []
        if request.user.is_authenticated:
            request.memberships = list(
                Membership.objects.select_related("organization", "user").filter(
                    user=request.user, is_active=True, organization__is_active=True
                )
            )
            request.access = self._resolve(request)
        with tenant_context(request.access.organization if request.access else None):
            response = self.get_response(request)
            if hasattr(response, "render") and not response.is_rendered:
                response.render()
            return response

    def _resolve(self, request):
        if not request.memberships:
            return None
        wanted = request.session.get(ORGANIZATION_KEY)
        membership = next(
            (m for m in request.memberships if str(m.organization.public_id) == wanted),
            request.memberships[0],
        )
        actual = Access.for_membership(membership)
        saved = request.session.get(PREVIEW_KEY)
        if not saved or not actual.can(Perm.PREVIEW):
            return actual
        role, plan = saved.get("role", ""), saved.get("plan", "")
        preview = Preview(
            role=role if role in Role.values else "", plan=plan if plan in Plan.values else ""
        )
        return Access.for_membership(membership, preview)
