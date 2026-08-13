from django_filters import FilterSet, BaseInFilter, CharFilter
from .models import Product


class CategoryInFilter(BaseInFilter, CharFilter):
    pass


class ProductFilter(FilterSet):
    categories = CategoryInFilter(field_name='category', lookup_expr="in")

    class Meta:
        model = Product
        fields = ['is_active']



