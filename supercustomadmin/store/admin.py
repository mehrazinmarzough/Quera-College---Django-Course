from django.contrib import admin, messages

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'category', 'is_active']
    list_editable = ['is_active']

    fieldsets = (
        ('Identification', {
            'fields': ('name', 'price', 'is_active')
        }),
        ('Details', {
            'classes': ('collapse',),
            'fields': ('category', 'company')
        }),
    )

    actions = ['make_inactive']

    def make_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(
            request, f"{updated} got inactive", messages.SUCCESS
        )

    make_inactive.short_description = 'Make inactive'



