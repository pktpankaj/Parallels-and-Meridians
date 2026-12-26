from django.db import transaction
from django.db.models import Max
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.core.errors import ConflictError, DomainError
from apps.tenancy.context import CrossTenantWrite, current_organization_id
from apps.tenancy.models import Organization

from . import color
from .models import Density, LiveTheme, ThemeVersion


def live_version(organization):
    live = LiveTheme.objects.select_related("version").filter(organization=organization).first()
    return live.version if live else None


def _lock(organization):
    """Serialize theme changes per organization."""
    if organization.pk != current_organization_id():
        raise CrossTenantWrite("Themes change inside their own organization's context.")
    Organization.objects.select_for_update().get(pk=organization.pk)


def get_version(public_id, *, lock=False):
    """A version of the active organization. Never trust one that the caller already holds."""
    versions = ThemeVersion.objects.select_for_update() if lock else ThemeVersion.objects
    try:
        return versions.get(public_id=public_id)
    except ThemeVersion.DoesNotExist:
        raise DomainError(_("That theme version does not exist."), "not_found") from None


@transaction.atomic
def create_draft(actor, *, accent, density=Density.COMFORTABLE):
    organization = actor.organization
    try:
        accent = color.normalize(accent)
    except ValueError as exc:
        raise DomainError(str(exc)) from None
    _lock(organization)
    last = ThemeVersion.objects.aggregate(last=Max("number"))["last"] or 0
    version = ThemeVersion.objects.create(
        number=last + 1,
        accent=accent,
        density=density,
        based_on=live_version(organization),
        created_by=actor.user,
        agent_key=actor.agent_key,
    )
    actor.record("design.theme.drafted", version, {"number": version.number, "accent": accent})
    return version


@transaction.atomic
def publish(actor, version):
    organization = actor.organization
    _lock(organization)
    version = get_version(version.public_id, lock=True)
    current = live_version(organization)
    if current == version:
        return version
    if version.published_at:
        raise ConflictError(_("This version was live before. Use restore instead."))
    if (version.based_on_id or None) != (current.pk if current else None):
        raise ConflictError(_("The live theme changed after this draft was made. Draft it again."))
    if not color.audit(version.accent)["passed"]:
        raise DomainError(
            _("This accent fails the contrast check, so it cannot go live."), "contrast_failed"
        )
    version.published_at = timezone.now()
    version.save(update_fields=["published_at"])
    _point_to(organization, version)
    actor.record(
        "design.theme.published",
        version,
        {"number": version.number, "replaced": current.number if current else None},
    )
    return version


@transaction.atomic
def restore(actor, version):
    organization = actor.organization
    _lock(organization)
    version = get_version(version.public_id, lock=True)
    current = live_version(organization)
    if not version.published_at:
        raise ConflictError(_("Only a version that was live before can be restored."))
    if current == version:
        return version
    _point_to(organization, version)
    actor.record(
        "design.theme.restored",
        version,
        {"number": version.number, "replaced": current.number if current else None},
    )
    return version


def _point_to(organization, version):
    LiveTheme.objects.update_or_create(organization=organization, defaults={"version": version})
