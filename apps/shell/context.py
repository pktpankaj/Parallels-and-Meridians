from apps.access.catalogue import Perm, Plan, Role
from apps.agents.models import AgentRun
from apps.core import flags
from apps.design.services import live_version

from .catalogue import navigation

SCHEMES = ("system", "light", "dark")


def shell(request):
    scheme = request.COOKIES.get("pnm_scheme", "system")
    context = {
        "scheme": scheme if scheme in SCHEMES else "system",
        "nav_collapsed": request.COOKIES.get("pnm_nav") == "collapsed",
        "Perm": {name: value for name, value in vars(Perm).items() if not name.startswith("_")},
    }
    access = getattr(request, "access", None)
    if access is None or request.path.startswith("/admin/"):
        return context
    themed = flags.is_enabled("design.tenant_theme", access.organization)
    theme = live_version(access.organization) if themed else None
    context |= {
        "access": access,
        "can": {permission: True for permission in access.permissions},
        "agents_state": access.decide(Perm.AGENTS_DELEGATE, "agents.core").value,
        "nav_groups": navigation(access),
        "theme": theme,
        "theme_key": f"{access.organization.public_id}-{theme.number if theme else 0}",
        "pending_approvals": (
            AgentRun.objects.filter(status=AgentRun.Status.AWAITING_APPROVAL).count()
            if access.decide(Perm.AGENTS_APPROVE, "agents.core") == "included"
            else 0
        ),
        "roles": Role.choices,
        "plans": Plan.choices,
        "can_preview": access.can(Perm.PREVIEW) or access.preview is not None,
    }
    return context
