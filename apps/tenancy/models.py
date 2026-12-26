import uuid

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.access.catalogue import Plan, Role

from .context import CrossTenantWrite, TenantContextMissing, current_organization_id


class Organization(models.Model):
    """Tenant boundary. M03 adds company profile, branches, departments and administration."""

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(_("name"), max_length=160)
    # Set by platform administrators until M06 connects subscriptions.
    plan = models.CharField(_("plan"), max_length=20, choices=Plan, default=Plan.EVOLVE)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Membership(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="memberships"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(_("role"), max_length=20, choices=Role, default=Role.MEMBER)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["organization__name"]
        constraints = [
            models.UniqueConstraint(fields=["organization", "user"], name="one_membership_per_org")
        ]

    def __str__(self):
        return f"{self.user} · {self.organization} ({self.role})"


class TenantManager(models.Manager):
    """Only returns the active organization's rows, and refuses to run without one."""

    def get_queryset(self):
        organization_id = current_organization_id()
        if organization_id is None:
            raise TenantContextMissing(
                f"{self.model.__name__}.objects needs an active organization. "
                "Use tenant_context(), or all_tenants for reviewed platform code."
            )
        return super().get_queryset().filter(organization_id=organization_id)


class TenantModel(models.Model):
    """Base class for every tenant-owned record in all 40 modules."""

    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="+")

    # First manager is Django's default: used by admin, related lookups and migrations.
    all_tenants = models.Manager()
    objects = TenantManager()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        active = current_organization_id()
        if active is None:
            raise TenantContextMissing(f"Saving {type(self).__name__} needs tenant_context().")
        if self.organization_id is None:
            self.organization_id = active
        if self.organization_id != active:
            raise CrossTenantWrite(f"{type(self).__name__} belongs to another organization.")
        super().save(*args, **kwargs)
