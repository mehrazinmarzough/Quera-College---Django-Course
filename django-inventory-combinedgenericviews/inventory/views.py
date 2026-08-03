from rest_framework import serializers
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response

from .models import Order, Product
from .pagination import OrderPagination
from .serializers import (
    OrderDetailSerializer,
    OrderUpdateSerializer, ProductSerializer, OrderListSerializer, OrderCreateSerializer,
)


class ProductListCreateAPIView(ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class ProductDetailAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class OrderListCreateAPIView(ListCreateAPIView):
    pagination_class = OrderPagination
    search_fields = ["tracking_code", "product__title"]
    ordering = ["-created_at"]
    ordering_fields = ["created_at", "total_price", "quantity"]
    filter_backends = [SearchFilter, OrderingFilter]

    def get_queryset(self):
        qs = Order.objects.exclude(status=Order.Status.CANCELED).select_related("product")
        status = self.request.query_params.get("status")
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_serializer_class(self):
        if self.request.method == "GET":
            return OrderListSerializer
        elif self.request.method == "POST":
            return OrderCreateSerializer

    def perform_create(self, serializer):
        product = serializer.validated_data["product"]
        quantity = serializer.validated_data["quantity"]
        total_price = product.price * quantity
        serializer.save(total_price=total_price)


class OrderDetailAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Order.objects.filter()
    lookup_field = "tracking_code"
    lookup_url_kwarg = "code"

    def get_serializer_class(self):
        if self.request.method == "GET" or self.request.method == "DELETE":
            return OrderDetailSerializer
        if self.request.method == "PUT" or self.request.method == "PATCH":
            return OrderUpdateSerializer

    def perform_update(self, serializer):
        instance = serializer.instance
        if instance.status == Order.Status.CANCELED:
            raise serializers.ValidationError({"non_field_errors": ["Canceled orders cannot be modified."]})

        new_quantity = serializer.validated_data.get("quantity", instance.quantity)
        new_total = instance.product.price * new_quantity
        serializer.save(total_price=new_total)

    def perform_destroy(self, instance):
        if instance.status == Order.Status.CANCELED:
            raise serializers.ValidationError({"non_field_errors": ["Canceled orders cannot be deleted."]})
        instance.delete()
