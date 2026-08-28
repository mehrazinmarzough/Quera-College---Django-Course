from core.admins.base import SoftDeleteAdmin
from django.contrib import admin
from .models import Tag


@admin.register(Tag)
class TagAdmin(SoftDeleteAdmin):
    list_display = ["id", "workspace", "name", "color"]
    search_fields = ["name"]
    list_filter = ["workspace"]
    ordering = ["-created_at"]
    list_display_links = ["id", "workspace"]
