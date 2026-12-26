import csv
import uuid
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.cache import cache_control, never_cache
from django.views.decorators.http import require_GET, require_POST

from apps.access.catalogue import FEATURES, Perm, Plan, Role
from apps.access.middleware import ORGANIZATION_KEY, PREVIEW_KEY
from apps.agents import runtime
from apps.agents.models import AgentRun
from apps.agents.registry import AGENTS, GOALS, Actor, execute
from apps.core import flags, health
from apps.core.errors import DomainError
from apps.core.models import AuditEvent
from apps.design import color
from apps.design.models import Density, ThemeVersion
from apps.design.services import live_version

from .access import feature_context, screen
from .catalogue import MODULES, STATE_LABELS, navigation
from .models import SavedView

# --------------------------------------------------------------- probes and shell assets


@never_cache
@require_GET
def healthz(request):
    return JsonResponse({"status": "ok"})


@never_cache
@require_GET
def readyz(request):
    """For load balancers. States only: details stay behind the diagnostics permission."""
    checks = health.run_checks()
    ready = all(check["state"] != health.FAIL for check in checks)
    body = {
        "status": "ready" if ready else "not_ready",
        "checks": {check["name"]: check["state"] for check in checks},
    }
    return JsonResponse(body, status=200 if ready else 503)


@require_GET
def manifest(request):
    # Icons are left out until the owner-approved logo files are in the repository.
    return JsonResponse(
        {
            "name": "Parallels & Meridians — Connected Work",
            "short_name": "P&M",
            "id": "/",
            "start_url": "/",
            "scope": "/",
            "display": "standalone",
            "background_color": "#F8F9FC",
            "theme_color": "#17243A",
        },
        content_type="application/manifest+json",
    )


@never_cache
@require_GET
def service_worker(request):
    assets = [static(path) for path in ("dist/app.css", "dist/app.js", "dist/htmx.min.js")]
    return render(
        request,
        "shell/sw.js",
        {"assets": [reverse("offline"), *assets], "version": settings.RELEASE_SHA or "dev"},
        content_type="text/javascript",
    )


@require_GET
def offline(request):
    return render(request, "shell/offline.html")


@cache_control(private=True, max_age=300)
@require_GET
def theme_css(request):
    accent = color.BRAND_ACCENT
    if request.access and flags.is_enabled("design.tenant_theme", request.access.organization):
        live = live_version(request.access.organization)
        accent = live.accent if live else accent
    return render(request, "shell/theme.css", color.accent_tokens(accent), content_type="text/css")


# --------------------------------------------------------------- session context


@login_required
@require_POST
def switch_organization(request):
    wanted = request.POST.get("organization", "")
    if wanted not in {str(m.organization.public_id) for m in request.memberships}:
        raise Http404
    request.session[ORGANIZATION_KEY] = wanted
    request.session.pop(PREVIEW_KEY, None)
    return redirect("home")


@login_required
@require_POST
def set_preview(request):
    """Preview a smaller role or plan. The middleware ignores it for anyone not entitled to it."""
    role, plan = request.POST.get("role", ""), request.POST.get("plan", "")
    if "exit" in request.POST or not (role in Role.values or plan in Plan.values):
        request.session.pop(PREVIEW_KEY, None)
    else:
        request.session[PREVIEW_KEY] = {"role": role, "plan": plan}
    return redirect("home")


# --------------------------------------------------------------- home, search, modules


@screen(Perm.HOME)
def home(request):
    access = request.access
    sees_agents = access.can(Perm.AGENTS_VIEW)
    runs = AgentRun.objects.select_related("delegated_by") if sees_agents else None
    states = [module.state for module in MODULES.values()]
    return render(
        request,
        "shell/home.html",
        {
            "waiting": runs.filter(status=AgentRun.Status.AWAITING_APPROVAL)[:5] if runs else [],
            "recent_runs": runs[:5] if sees_agents else [],
            "events": (
                AuditEvent.objects.filter(organization=access.organization).select_related("user")[
                    :6
                ]
                if access.can(Perm.ACTIVITY)
                else []
            ),
            "state_counts": [
                {"state": state, "label": label, "count": states.count(state)}
                for state, label in STATE_LABELS.items()
            ],
            "goals": available_goals(access),
        },
    )


@screen(Perm.HOME)
def command(request):
    """Search over places and outcomes this person can actually open."""
    query = request.GET.get("q", "").strip().lower()[:80]
    access = request.access
    pages = [
        ("home", _("Home"), Perm.HOME),
        ("approvals", _("Approvals"), Perm.AGENTS_APPROVE),
        ("agents", _("Agents"), Perm.AGENTS_VIEW),
        ("activity", _("Activity"), Perm.ACTIVITY),
        ("design-studio", _("Design system studio"), Perm.THEME_VIEW),
        ("components", _("Component showcase"), Perm.PLATFORM),
        ("breakpoints", _("Breakpoint preview"), Perm.PLATFORM),
        ("inventory", _("Feature inventory"), Perm.PLATFORM),
        ("switches", _("Operational switches"), Perm.FLAGS),
        ("diagnostics", _("Developer diagnostics"), Perm.DIAGNOSTICS),
    ]
    places = [
        {"label": label, "hint": "", "url": reverse(route)}
        for route, label, permission in pages
        if access.can(permission) and query in label.lower()
    ]
    if query:
        for section in navigation(access):
            for item in section["items"]:
                module = item["module"]
                if query in f"{module.nav_label} {module.name} {module.code}".lower():
                    places.append(
                        {
                            "label": module.nav_label,
                            "hint": f"{module.code} · {module.state_label}",
                            "url": reverse("module", args=[module.code]),
                        }
                    )
    goals = [
        goal for goal in available_goals(access) if query in f"{goal.label} {goal.outcome}".lower()
    ]
    return render(
        request, "shell/_command.html", {"places": places[:12], "goals": goals, "query": query}
    )


@login_required
def module(request, code):
    found = MODULES.get(code)
    if found is None:
        raise Http404
    return screen(found.permission, found.feature)(_module)(request, found)


def _module(request, found):
    return render(request, "shell/module.html", {"module": found, "rows": found.screen_rows()})


@login_required
def feature_info(request, key):
    """Drawer that explains a locked feature. It never contains tenant data."""
    if key not in FEATURES or request.access is None:
        raise Http404
    return render(request, "shell/_locked.html", feature_context(key))


# --------------------------------------------------------------- feature inventory

COLUMNS = {"module": "Module", "area": "Area", "state": "State"}
SORTS = {
    "screen": lambda row: row["screen"].lower(),
    "module": lambda row: row["module"].code,
    "area": lambda row: (row["area"].lower(), row["module"].code),
    "state": lambda row: (list(STATE_LABELS).index(row["state"]), row["module"].code),
}
VIEW_FIELDS = ("q", "group", "state", "sort", "dir", "hide")


def _clean_view_query(source):
    pairs = [(field, value) for field in VIEW_FIELDS for value in source.getlist(field) if value]
    return urlencode(pairs)


@screen(Perm.PLATFORM)
def inventory(request):
    params = request.GET
    query = params.get("q", "").strip().lower()
    group, state = params.get("group", ""), params.get("state", "")
    sort = params.get("sort") if params.get("sort") in SORTS else "module"
    descending = params.get("dir") == "desc"
    rows = [
        row
        for module in MODULES.values()
        for row in module.screen_rows()
        if (not group or module.group.key == group)
        and (not state or row["state"] == state)
        and (
            not query
            or query in f"{row['screen']} {module.code} {module.name} {module.area}".lower()
        )
    ]
    rows.sort(key=SORTS[sort], reverse=descending)

    if params.get("format") == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="feature-inventory.csv"'
        writer = csv.writer(response)
        writer.writerow(["Screen", "Module", "Module name", "Area", "State"])
        for row in rows:
            found = row["module"]
            writer.writerow([row["screen"], found.code, found.name, row["area"], row["state"]])
        return response

    hidden = [column for column in params.getlist("hide") if column in COLUMNS]
    base = [(k, v) for k in ("q", "group", "state", "hide") for v in params.getlist(k) if v]
    headers = [
        {
            "key": key,
            "label": label,
            "active": key == sort,
            "descending": descending,
            "query": urlencode(
                [*base, ("sort", key), ("dir", "asc" if descending or key != sort else "desc")]
            ),
        }
        for key, label in {"screen": "Screen", **COLUMNS}.items()
        if key not in hidden
    ]
    context = {
        "page": Paginator(rows, 25).get_page(params.get("page")),
        "headers": headers,
        "columns": COLUMNS,
        "hidden": hidden,
        "groups": sorted({m.group for m in MODULES.values()}, key=lambda g: g.modules),
        "states": STATE_LABELS,
        "filters": {"q": params.get("q", ""), "group": group, "state": state},
        "sort": sort,
        "direction": "desc" if descending else "asc",
        "query_string": _clean_view_query(params),
        "saved_views": SavedView.objects.filter(user=request.user, screen="inventory"),
    }
    partial = request.htmx and not request.htmx.boosted and not request.htmx.history_restore_request
    template = "shell/_inventory_grid.html" if partial else "shell/inventory.html"
    return render(request, template, context)


@screen(Perm.PLATFORM)
def inventory_item(request, code):
    found = MODULES.get(code)
    if found is None:
        raise Http404
    context = {
        "module": found,
        "feature": FEATURES[found.feature],
        "feature_state": request.access.feature_state(found.feature).value,
        "allowed": request.access.can(found.permission),
    }
    return render(request, "shell/_inventory_item.html", context)


@screen(Perm.PLATFORM)
@require_POST
def save_view(request):
    from django.http import QueryDict

    name = request.POST.get("name", "").strip()[:60]
    if not name:
        raise DomainError(_("Give the view a name."))
    query = _clean_view_query(QueryDict(request.POST.get("query", "")))
    if len(query) > 500:
        raise DomainError(_("This view has too many filters to save."))
    try:
        with transaction.atomic():
            SavedView.objects.create(user=request.user, screen="inventory", name=name, query=query)
    except IntegrityError:
        raise DomainError(_("You already have a view with that name.")) from None
    messages.success(request, _("View saved."))
    return redirect(f"{reverse('inventory')}?{query}")


@screen(Perm.PLATFORM)
@require_POST
def delete_view(request, pk):
    get_object_or_404(SavedView.objects.filter(user=request.user), pk=pk).delete()
    messages.success(request, _("View deleted."))
    return redirect("inventory")


# --------------------------------------------------------------- platform tools


@screen(Perm.FLAGS)
def switches(request):
    if request.method == "POST":
        execute(
            Actor(request.access),
            "platform.flag.set",
            {"flag": request.POST.get("flag"), "enabled": request.POST.get("enabled") == "true"},
        )
        messages.success(request, _("Switch updated."))
        return redirect("switches")
    rows = [
        {"flag": flag, "enabled": flags.is_enabled(key, request.access.organization)}
        for key, flag in flags.FLAGS.items()
    ]
    return render(request, "shell/switches.html", {"rows": rows})


@screen(Perm.DIAGNOSTICS)
def diagnostics(request):
    return render(
        request,
        "shell/diagnostics.html",
        {"checks": health.run_checks(), "release": health.release()},
    )


@screen(Perm.PLATFORM)
def components(request):
    return render(
        request,
        "shell/components.html",
        {"statuses": AgentRun.Status.choices, "feature_key": "integrations.core"},
    )


@screen(Perm.PLATFORM)
def breakpoints(request):
    targets = {
        "home": _("Home"),
        "inventory": _("Feature inventory"),
        "design-studio": _("Design system studio"),
        "agents": _("Agents"),
    }
    chosen = request.GET.get("screen", "home")
    chosen = chosen if chosen in targets else "home"
    return render(request, "shell/breakpoints.html", {"targets": targets, "chosen": chosen})


# --------------------------------------------------------------- design system studio


@screen(Perm.THEME_VIEW)
def design_studio(request):
    versions = list(ThemeVersion.objects.select_related("created_by", "based_on")[:20])
    live = live_version(request.access.organization)
    accent = request.GET.get("accent") or (live.accent if live else color.BRAND_ACCENT)
    try:
        audit = color.audit(accent)
    except ValueError as exc:
        messages.error(request, str(exc))
        audit = color.audit(color.BRAND_ACCENT)
    suggested = color.suggest(audit["accent"])
    context = {
        "audit": audit,
        "suggested": suggested if suggested != audit["accent"] else None,
        "density": request.GET.get("density") or (live.density if live else Density.COMFORTABLE),
        "densities": Density.choices,
        "tokens": color.accent_tokens(audit["accent"]),
        "versions": versions,
        "live": live,
        "live_id": live.pk if live else None,
        "theme_enabled": flags.is_enabled("design.tenant_theme", request.access.organization),
    }
    template = "shell/_contrast.html" if request.htmx else "shell/design_studio.html"
    return render(request, template, context)


@screen(Perm.THEME_VIEW)
@require_POST
def theme_action(request, operation):
    actor = Actor(request.access)
    if operation == "draft":
        data = {key: request.POST.get(key, "") for key in ("accent", "density")}
        result = execute(actor, "design.theme.draft", data)
    elif operation in ("publish", "restore"):
        result = execute(
            actor, f"design.theme.{operation}", {"version": request.POST.get("version")}
        )
    else:
        raise Http404
    messages.success(request, result["summary"])
    return redirect("design-studio")


# --------------------------------------------------------------- agents


def available_goals(access):
    """Goals whose non-approval steps this person could authorize."""
    from apps.agents.registry import ACTIONS

    if access.decide(Perm.AGENTS_DELEGATE, runtime.FEATURE) != "included":
        return []
    return [
        goal
        for goal in GOALS.values()
        if all(
            ACTIONS[tool].needs_approval or access.can(ACTIONS[tool].permission)
            for tool in AGENTS[goal.agent].tools
        )
    ]


def _fields(goal, data):
    fields = []
    for name, field in goal.input_serializer().fields.items():
        is_color = type(field).__name__ == "HexField"
        value = data.get(name) or (color.BRAND_ACCENT if is_color else "")
        choices = getattr(field, "choices", {})
        fields.append(
            {
                "name": name,
                "label": field.label,
                "choices": list(choices.items()),
                "is_color": is_color,
                "value": value,
                "display": choices.get(value, value),
            }
        )
    return fields


@screen(Perm.AGENTS_VIEW, runtime.FEATURE)
def agents(request):
    runs = AgentRun.objects.select_related("delegated_by")
    status = request.GET.get("status", "")
    if status in AgentRun.Status.values:
        runs = runs.filter(status=status)
    return render(
        request,
        "agents/list.html",
        {
            "page": Paginator(runs, 20).get_page(request.GET.get("page")),
            "statuses": AgentRun.Status.choices,
            "status": status,
            "agents": AGENTS.values(),
        },
    )


@screen(Perm.AGENTS_DELEGATE, runtime.FEATURE)
def delegate(request):
    goals = available_goals(request.access)
    key = request.GET.get("goal", "")
    goal = next((g for g in goals if g.key == key), None)
    context = {"goals": goals, "goal": goal}
    if goal:
        context |= {"agent": AGENTS[goal.agent], "fields": _fields(goal, request.GET)}
    return render(request, "agents/_delegate.html", context)


@screen(Perm.AGENTS_DELEGATE, runtime.FEATURE)
@require_POST
def plan(request):
    data = request.POST.dict()
    try:
        goal, values, steps = runtime.plan(request.access, data.get("goal", ""), data)
    except DomainError as exc:
        goal = GOALS.get(data.get("goal", ""))
        if goal is None:
            raise
        context = {
            "goal": goal,
            "agent": AGENTS[goal.agent],
            "fields": _fields(goal, data),
            "error": exc.message,
        }
        return render(request, "agents/_delegate.html", context)
    from apps.agents.registry import ACTIONS

    return render(
        request,
        "agents/_plan.html",
        {
            "goal": goal,
            "agent": AGENTS[goal.agent],
            "values": values,
            "inputs": [
                {"label": field["label"], "display": field["display"]}
                for field in _fields(goal, values)
            ],
            "steps": [ACTIONS[step.action] for step in steps],
            "request_key": uuid.uuid4().hex,
        },
    )


@screen(Perm.AGENTS_DELEGATE, runtime.FEATURE)
@require_POST
def start_run(request):
    data = request.POST.dict()
    run, _created = runtime.start(
        request.access, data.get("goal", ""), data, data.get("request_key", "")
    )
    return redirect("run", public_id=run.public_id)


def _run_or_404(public_id):
    return get_object_or_404(
        AgentRun.objects.select_related("delegated_by").prefetch_related("steps__decided_by"),
        public_id=public_id,
    )


@screen(Perm.AGENTS_VIEW, runtime.FEATURE)
def run(request, public_id):
    found = _run_or_404(public_id)
    access = request.access
    context = {
        "run": found,
        "inputs": _fields(found.goal, found.goal_input) if found.goal else [],
        "steps": [
            {
                "step": step,
                "can_decide": step.status == step.Status.AWAITING_APPROVAL
                and access.can(Perm.AGENTS_APPROVE)
                and step.action is not None
                and access.can(step.action.permission),
            }
            for step in found.steps.all()
        ],
        "events": AuditEvent.objects.filter(
            organization=access.organization,
            target_type="agents.agentrun",
            target_id=str(found.public_id),
        )
        .select_related("user")
        .order_by("id"),
        "can_control": access.can(Perm.AGENTS_DELEGATE)
        and (found.delegated_by_id == request.user.pk or access.can(Perm.AGENTS_APPROVE)),
    }
    return render(request, "agents/_run.html" if request.htmx else "agents/run.html", context)


@screen(Perm.AGENTS_VIEW, runtime.FEATURE)
@require_POST
def run_action(request, public_id, operation):
    found = _run_or_404(public_id)
    if operation in ("approve", "reject"):
        try:
            position = int(request.POST.get("step", ""))
        except ValueError:
            raise DomainError(_("Choose a step to decide.")) from None
        runtime.decide(
            request.access,
            found,
            position,
            approve=operation == "approve",
            note=request.POST.get("note", ""),
        )
        text = _("Approved.") if operation == "approve" else _("Rejected. Nothing was published.")
    elif operation == "cancel":
        runtime.cancel(request.access, found)
        text = _("Run stopped.")
    elif operation == "retry":
        runtime.retry(request.access, found)
        text = _("Retrying the failed step.")
    else:
        raise Http404
    messages.success(request, text)
    return redirect("run", public_id=public_id)


@screen(Perm.AGENTS_APPROVE, runtime.FEATURE)
def approvals(request):
    runs = (
        AgentRun.objects.filter(status=AgentRun.Status.AWAITING_APPROVAL)
        .select_related("delegated_by")
        .prefetch_related("steps")
        .order_by("id")
    )
    page = Paginator(runs, 20).get_page(request.GET.get("page"))
    rows = [
        {"run": item, "step": next(s for s in item.steps.all() if s.status == "awaiting_approval")}
        for item in page
    ]
    return render(request, "agents/approvals.html", {"page": page, "rows": rows})


@screen(Perm.ACTIVITY)
def activity(request):
    events = AuditEvent.objects.filter(organization=request.access.organization).select_related(
        "user"
    )
    actor = request.GET.get("actor", "")
    if actor in AuditEvent.Actor.values:
        events = events.filter(actor_kind=actor)
    return render(
        request,
        "shell/activity.html",
        {
            "page": Paginator(events, 30).get_page(request.GET.get("page")),
            "actors": AuditEvent.Actor.choices,
            "actor": actor,
        },
    )
