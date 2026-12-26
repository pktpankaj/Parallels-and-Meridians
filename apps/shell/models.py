from django.conf import settings
from django.db import models

from apps.tenancy.models import TenantModel


class SavedView(TenantModel):
    """A person's named filter, sort and column choice for one grid."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    screen = models.CharField(max_length=80)
    name = models.CharField(max_length=60)
    query = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta(TenantModel.Meta):
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "user", "screen", "name"], name="saved_view_name"
            )
        ]

    def __str__(self):
        return self.name
