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


class OwnedQuerySet(models.QuerySet):
    """Rows never move to another organization, whichever manager is used."""

    def _tenant_field(self, name):
        field = self.model._meta.get_field(name)
        if field.name == "organization":
            raise CrossTenantWrite(f"{self.model.__name__} cannot move to another organization.")
        return field if _is_tenant_reference(field) else None

    def update(self, **kwargs):
        for name, value in kwargs.items():
            field = self._tenant_field(name)
            if field and value is not None:
                self._check_target(field, value)
        return super().update(**kwargs)

    def _check_target(self, field, value):
        raise CrossTenantWrite(f"Change {field.name} through the tenant manager or save().")

    def bulk_update(self, objs, fields, batch_size=None):
        for name in fields:
            if self._tenant_field(name):
                raise CrossTenantWrite(f"Change {name} with save(), which checks its owner.")
        return super().bulk_update(objs, fields, batch_size=batch_size)


class TenantQuerySet(OwnedQuerySet):
    """Bulk writes with the same ownership rules as `save()`."""

    def _check_target(self, field, value):
        if hasattr(value, "resolve_expression"):
            raise CrossTenantWrite(f"{field.name} needs a record, not an expression.")
        _check_references(field, {value.pk if isinstance(value, models.Model) else value})

    def bulk_create(self, objs, *args, update_conflicts=False, **kwargs):
        if update_conflicts:
            raise CrossTenantWrite("update_conflicts could change another organization's row.")
        objs = list(objs)
        for obj in objs:
            obj._claim()
        for field in self.model._meta.concrete_fields:
            if _is_tenant_reference(field):
                _check_references(field, {getattr(obj, field.attname) for obj in objs})
        return super().bulk_create(objs, *args, **kwargs)

    def bulk_update(self, objs, fields, batch_size=None):
        objs = list(objs)
        for obj in objs:
            obj._claim()
        return super().bulk_update(objs, fields, batch_size=batch_size)


def _is_tenant_reference(field):
    related = field.related_model
    return bool(
        field.many_to_one and isinstance(related, type) and issubclass(related, TenantModel)
    )


def _check_references(field, keys):
    keys = {key for key in keys if key is not None}
    if not keys:
        return
    owned = field.related_model.all_tenants.filter(
        pk__in=keys, organization_id=current_organization_id()
    )
    if owned.count() != len(keys):
        raise CrossTenantWrite(f"{field.name} belongs to another organization.")


class TenantManager(models.Manager.from_queryset(TenantQuerySet)):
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
    all_tenants = models.Manager.from_queryset(OwnedQuerySet)()
    objects = TenantManager()

    class Meta:
        abstract = True

    def save(self, *args, update_fields=None, **kwargs):
        self._claim()
        for field in self._meta.concrete_fields:
            changing = update_fields is None or {field.name, field.attname} & set(update_fields)
            if changing and _is_tenant_reference(field):
                _check_references(field, {getattr(self, field.attname)})
        super().save(*args, update_fields=update_fields, **kwargs)

    def _do_update(self, base_qs, using, pk_val, *args, **kwargs):
        # Match on the owner as well, so relabelling a loaded record cannot take it over.
        own = base_qs.filter(organization_id=self.organization_id)
        updated = super()._do_update(own, using, pk_val, *args, **kwargs)
        if not updated and base_qs.filter(pk=pk_val).exists():
            raise CrossTenantWrite(f"{type(self).__name__} belongs to another organization.")
        return updated

    def delete(self, *args, **kwargs):
        self._claim()
        return super().delete(*args, **kwargs)

    def _claim(self):
        """Take the active organization, or refuse a record that belongs to another one."""
        active = current_organization_id()
        if active is None:
            raise TenantContextMissing(f"Saving {type(self).__name__} needs tenant_context().")
        if self.organization_id is None:
            self.organization_id = active
        if self.organization_id != active:
            raise CrossTenantWrite(f"{type(self).__name__} belongs to another organization.")
