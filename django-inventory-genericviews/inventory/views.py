from rest_framework.generics import (
    ListAPIView,
    CreateAPIView,
    RetrieveAPIView,
    UpdateAPIView,
    DestroyAPIView,
)

from .models import Product
from .serializers import ProductSerializer


class ProductListAPIView(ListAPIView):
    queryset=Product.objects.all()
    serializer_class=ProductSerializer



class ProductCreateAPIView(CreateAPIView):
    queryset=Product.objects.all()
    serializer_class=ProductSerializer


class ProductRetrieveAPIView(RetrieveAPIView):
    queryset=Product.objects.all()
    serializer_class=ProductSerializer
    lookup_url_kwarg="id"


class ProductUpdateAPIView(UpdateAPIView):
    queryset=Product.objects.all()
    serializer_class=ProductSerializer
    lookup_url_kwarg="id"


class ProductDestroyAPIView(DestroyAPIView):
    queryset=Product.objects.all()
    serializer_class=ProductSerializer
    lookup_url_kwarg="id"
