from django.contrib import admin
from .models import Product, Company, Category, Address


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['postal_address', 'city']
    list_filter = ['city']


class ProductInline(admin.TabularInline):
    model = Product
    extra = 0


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    inlines = [ProductInline]


class ProductInline(admin.StackedInline):
    model = Product
    extra = 0


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    inlines = [ProductInline]



@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'category', 'company', 'price', 'is_active']
    list_filter = ['category', 'company']
    sortable_by = ['price']
    list_display_links = ('id', 'name')

    fieldsets = (
        ("Identification", {
            "fields": ("name", "price", "is_active"),
            # "description": "Title and Author will be set here."
        }),
        ("Details", {
            "classes": ("collapse",),
            "fields": ("category", "company"),
        })
    )

    list_editable = ["is_active"]

    @admin.action(description="Make inactive")
    def make_inactive(self, request, queryset):
        queryset.update(is_active=False)
    actions = ['make_inactive']

