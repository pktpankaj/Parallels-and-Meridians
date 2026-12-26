from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import ThemeVersion


@admin.register(ThemeVersion)
class ThemeVersionAdmin(ModelAdmin):
    """Read-only: themes change through the governed services only."""

    list_display = ["organization", "number", "accent", "density", "created_by", "published_at"]
    list_select_related = ["organization", "created_by"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
