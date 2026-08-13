from rest_framework.generics import ListAPIView

from .models import Product
from .serializers import ProductSerializer

# TODO
# - Import SearchFilter and OrderingFilter
# - Import DjangoFilterBackend
# - Import ProductFilter

# - Add DjangoFilterBackend, SearchFilter, and OrderingFilter to filter_backends
# - Connect ProductFilter using filterset_class
# - Add search_fields to enable searching by name and brand
# - Add ordering_fields to allow sorting by price and name
# - Set the default ordering to name

class ProductListView(ListAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer