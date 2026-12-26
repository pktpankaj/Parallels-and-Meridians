from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView

from apps.access.api import AccessPermission
from apps.access.catalogue import Perm
from apps.agents import api
from apps.identity.forms import SignInForm
from apps.shell import views

api_urls = [
    path("context", api.ContextView.as_view(), name="api-context"),
    path("capabilities", api.CapabilityView.as_view(), name="api-capabilities"),
    path("runs", api.RunListView.as_view(), name="api-runs"),
    path("runs/<uuid:public_id>", api.RunView.as_view(), name="api-run"),
    path("runs/<uuid:public_id>/decision", api.RunDecisionView.as_view(), name="api-run-decision"),
    path("runs/<uuid:public_id>/cancel", api.RunCancelView.as_view(), name="api-run-cancel"),
    path("runs/<uuid:public_id>/retry", api.RunRetryView.as_view(), name="api-run-retry"),
]


class SchemaView(SpectacularAPIView):
    # The library defaults to a public schema, so the platform rule is set explicitly.
    permission_classes = [AccessPermission]
    required_permission = Perm.DIAGNOSTICS


api_urls.append(path("schema", SchemaView.as_view(), name="api-schema"))

urlpatterns = [
    path("healthz", views.healthz, name="healthz"),
    path("readyz", views.readyz, name="readyz"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("sw.js", views.service_worker, name="service-worker"),
    path("offline/", views.offline, name="offline"),
    path("theme.css", views.theme_css, name="theme-css"),
    path("admin/", admin.site.urls),
    path("api/v1/", include(api_urls)),
    path("language/", include("django.conf.urls.i18n")),
    path(
        "sign-in/",
        LoginView.as_view(authentication_form=SignInForm, redirect_authenticated_user=True),
        name="login",
    ),
    path("sign-out/", LogoutView.as_view(), name="logout"),
    path("", views.home, name="home"),
    path("organization/", views.switch_organization, name="switch-organization"),
    path("preview/", views.set_preview, name="set-preview"),
    path("command/", views.command, name="command"),
    re_path(r"^modules/(?P<code>M\d\d)/$", views.module, name="module"),
    path("features/<str:key>/", views.feature_info, name="feature-info"),
    path("activity/", views.activity, name="activity"),
    path("platform/inventory/", views.inventory, name="inventory"),
    path("platform/inventory/views/", views.save_view, name="save-view"),
    path("platform/inventory/views/<int:pk>/delete/", views.delete_view, name="delete-view"),
    path("platform/inventory/<str:code>/", views.inventory_item, name="inventory-item"),
    path("platform/switches/", views.switches, name="switches"),
    path("platform/diagnostics/", views.diagnostics, name="diagnostics"),
    path("platform/components/", views.components, name="components"),
    path("platform/breakpoints/", views.breakpoints, name="breakpoints"),
    path("platform/design/", views.design_studio, name="design-studio"),
    path("platform/design/<str:operation>/", views.theme_action, name="theme-action"),
    path("agents/", views.agents, name="agents"),
    path("agents/delegate/", views.delegate, name="delegate"),
    path("agents/plan/", views.plan, name="plan"),
    path("agents/runs/", views.start_run, name="start-run"),
    path("agents/runs/<uuid:public_id>/", views.run, name="run"),
    path("agents/runs/<uuid:public_id>/<str:operation>/", views.run_action, name="run-action"),
    path("approvals/", views.approvals, name="approvals"),
]
