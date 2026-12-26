"""Bind every change to the organization the caller had in front of them.

The active organization lives in the session, so another tab or a revoked membership can change
it after a page was rendered. A form or client therefore names the organization it was working
in, and a mismatch is refused before anything is read or written.
"""

from django.utils.translation import gettext as _

from apps.core.errors import ConflictError, DomainError

HEADER = "X-Organization"
FIELD = "acting_organization"
SAFE_METHODS = ("GET", "HEAD", "OPTIONS")


def require_intent(request):
    """Call before any permission decision: those would be about the wrong organization."""
    supplied = request.headers.get(HEADER, "")
    if not supplied and request.content_type != "application/json":
        supplied = request.POST.get(FIELD, "")
    if not supplied:
        if request.method in SAFE_METHODS:
            return
        raise DomainError(
            _("This request does not say which organization it is for."), "organization_required"
        )
    if supplied != str(request.access.organization.public_id):
        raise ConflictError(
            _(
                "This page was opened for another organization. Nothing was changed. "
                "Check your organization, then try again."
            ),
            "organization_changed",
        )
