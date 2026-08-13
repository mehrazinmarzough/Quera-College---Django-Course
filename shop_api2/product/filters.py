from django_filters import FilterSet
from .models import Product

# TODO
# - Import BaseInFilter, and CharFilter from django_filters
# - Create a custom CategoryInFilter class using BaseInFilter + CharFilter
#   so the API can accept multiple categories (e.g., ?categories=phone,laptop)
# - Inside ProductFilter, add a "categories" filter using CategoryInFilter
#   and set lookup_expr="in" to enable category__in filtering
# - Add a Meta class connecting ProductFilter to the Product model
# - In Meta.fields, allow filtering by "is_active"
class ProductFilter(FilterSet):
    pass



