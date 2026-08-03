from django.contrib import admin
from .models import Report

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'reporter', 'category', 'is_public', 'created_at')
    list_filter = ('is_public', 'category')
    search_fields = ('title', 'reporter', 'category')
