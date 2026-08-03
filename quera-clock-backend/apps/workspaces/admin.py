from core.admins.base import SoftDeleteAdmin
from django.contrib import admin
from unfold.admin import TabularInline
from .models import WorkspaceMembership, Workspace


class WorkspaceMembershipInline(TabularInline):
    model = WorkspaceMembership
    extra = 0


@admin.register(Workspace)
class WorkspaceAdmin(SoftDeleteAdmin):
    list_display = ["name", "owner", "created_at"]
    search_fields = ["name", "owner__mobile"]
    list_filter = ["created_at"]
    ordering = ["name"]
    list_display_links = ["name", "owner"]
    inlines = [WorkspaceMembershipInline]


@admin.register(WorkspaceMembership)
class WorkspaceMembershipAdmin(SoftDeleteAdmin):
    list_display = ["id", "workspace", "user", "role", "is_active", "joined_at"]
    search_fields = ["workspace__name", "user__mobile"]
    list_filter = ["role", "is_active", "joined_at"]
    list_display_links = ["id", "workspace"]

