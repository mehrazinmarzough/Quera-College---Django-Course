from core.admins.base import SoftDeleteAdmin
from django.contrib import admin
from .models import Project


@admin.register(Project)
class ProjectAdmin(SoftDeleteAdmin):
    list_display = ["id", "workspace", "name", "client", "is_archived"]
    search_fields = ["name"]
    list_filter = ["workspace"]
    ordering = ["-created_at"]
    list_display_links = ["id", "workspace"]
