"""One decorator that gives every page the same sign-in, tenant, permission and error handling."""

import functools
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from apps.access.catalogue import FEATURES, Plan
from apps.access.intent import require_intent
from apps.access.policy import State
from apps.core.errors import DomainError


def feature_context(key):
    feature = FEATURES[key]
    return {
        "feature": feature,
        "plan": None if feature.membership else Plan(feature.plan).label,
        "membership": feature.membership,
    }


def back(request, fallback="home"):
    target = request.META.get("HTTP_REFERER", "")
    safe = url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    )
    return redirect(target if safe else fallback)


def problem(request, exc):
    if request.htmx:
        response = HttpResponse(status=exc.status)
        response["HX-Trigger"] = json.dumps({"toast": {"text": str(exc.message), "kind": "error"}})
        return response
    messages.error(request, exc.message)
    return back(request)


def screen(permission, feature=None):
    def decorate(view):
        @functools.wraps(view)
        @login_required
        def wrapped(request, *args, **kwargs):
            access = request.access
            if access is None:
                return render(request, "shell/no_organization.html", status=403)
            try:
                require_intent(request)
            except DomainError as exc:
                if request.method == "GET":  # The page itself is out of date, so reload it.
                    if request.htmx:
                        return HttpResponse(headers={"HX-Refresh": "true"})
                    return HttpResponse(str(exc.message), status=exc.status)
                return problem(request, exc)
            state = access.decide(permission, feature)
            if state == State.DENIED:
                return render(request, "403.html", status=403)
            if state != State.INCLUDED:
                return render(request, "shell/locked.html", feature_context(feature), status=403)
            try:
                return view(request, *args, **kwargs)
            except DomainError as exc:
                return problem(request, exc)

        wrapped.required_permission = permission
        return wrapped

    return decorate
