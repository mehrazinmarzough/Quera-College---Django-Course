from core.admins.base import SoftDeleteAdmin
from django.contrib import admin
from .models import Client


@admin.register(Client)
class ClientAdmin(SoftDeleteAdmin):
    list_display = ["id", "workspace", "name"]
    search_fields = ["name"]
    list_filter = ["workspace"]
    ordering = ["-created_at"]
    list_display_links = ["id", "workspace"]
