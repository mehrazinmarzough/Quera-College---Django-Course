from rest_framework import viewsets, mixins, status
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination


from inventory.models import Product, Order, Note
from inventory.serializers import (ProductSerializer,
                                   OrderDetailSerializer,
                                   OrderListSerializer,
                                   OrderCreateSerializer,
                                   OrderUpdateSerializer,
                                   NoteSerializer)


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title"]
    ordering_fields = ["price", "stock", "created_at"]
    ordering = ["-created_at"]
    pagination_class = None
    lookup_field = "id"
    lookup_url_kwarg = "id"

    def get_queryset(self):
        return Product.objects.filter(is_active=True).order_by("-created_at")


class OrderPagination(PageNumberPagination):
    page_size = 5


class OrderViewSet(viewsets.ModelViewSet):
    lookup_field = "tracking_code"
    lookup_url_kwarg = "code"
    pagination_class = OrderPagination

    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["tracking_code", "product__title"]
    ordering_fields = ["quantity", "total_price", "created_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = Order.objects.select_related("product").order_by("-created_at")
        if self.action == "list":
            qs = qs.exclude(status=Order.STATUS_CANCELED)
        return qs

    def get_serializer_class(self):
        action = self.action
        if action == "retrieve":
            return OrderDetailSerializer
        elif action == "list":
            return OrderListSerializer
        elif action == "create":
            return OrderCreateSerializer
        elif action == "update" or action == "partial_update":
            return OrderUpdateSerializer
        else:
            return OrderDetailSerializer

    def perform_destroy(self, instance):
        if instance.status == Order.STATUS_CANCELED:
            raise ValidationError({"non_field_errors": ["Canceled orders cannot be deleted."]}, code=status.HTTP_400_BAD_REQUEST)
        instance.delete()

    def perform_create(self, serializer):
        quantity = serializer.validated_data["quantity"]
        product = serializer.validated_data["product"]
        total_price = quantity * product.price
        serializer.save(total_price=total_price, status=Order.STATUS_PENDING)

    def perform_update(self, serializer):
        order = serializer.instance
        if order.status == Order.STATUS_CANCELED:
            raise ValidationError({"non_field_errors": ["Canceled orders cannot be modified."]}, code=status.HTTP_400_BAD_REQUEST)
        quantity = serializer.validated_data.get("quantity", order.quantity)
        product = serializer.validated_data.get("product", order.product)
        total_price = quantity * product.price
        serializer.save(total_price=total_price)
        return Response(serializer.data)


class NoteViewSet(viewsets.GenericViewSet,
                  mixins.ListModelMixin,
                  mixins.CreateModelMixin,
                  mixins.RetrieveModelMixin):

    serializer_class = NoteSerializer
    pagination_class = None

    def get_queryset(self):
        qs = Note.objects.select_related("order").order_by("-created_at")
        order_code = self.request.query_params.get("order")
        if order_code:
            qs = qs.filter(order__tracking_code=order_code)
        return qs

