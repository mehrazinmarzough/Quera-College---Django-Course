from django.contrib import admin

from .models import Product, Address, Company, Category


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'category', 'company', 'price']
    list_filter = ['category', 'company']
    sortable_by = ['price']
    list_display_links = ['id', 'name']


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['postal_address', 'city']
    list_filter = ['city']


class CategoryInline(admin.StackedInline):
    model = Product
    extra = 0
    show_change_link = True


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_select_related = True
    inlines = [CategoryInline]


class CompanyInline(admin.TabularInline):
    model = Product
    extra = 0
    show_change_link = True


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_select_related = True
    inlines = [CompanyInline]


