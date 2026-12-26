from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import AgentRun


@admin.register(AgentRun)
class AgentRunAdmin(ModelAdmin):
    """Read-only: runs change through the governed runtime only."""

    list_display = ["created_at", "organization", "goal_key", "agent_key", "delegated_by", "status"]
    list_filter = ["status"]
    list_select_related = ["organization", "delegated_by"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
