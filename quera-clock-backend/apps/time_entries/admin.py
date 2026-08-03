from core.admins.base import SoftDeleteAdmin
from django.contrib import admin
from .models import TimeEntry


@admin.register(TimeEntry)
class TimeEntryAdmin(SoftDeleteAdmin):
    list_display = ["id", "workspace", "user", "project", "start_time", "end_time"]
    search_fields = ["description"]
    list_filter = ["workspace", "project", "start_time"]
    ordering = ["-created_at"]
    list_display_links = ["id", "workspace"]
