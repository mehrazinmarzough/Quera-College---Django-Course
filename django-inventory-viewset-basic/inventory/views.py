from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ViewSet):
    def list(self, request):
        qs = Order.objects.all().order_by("-created_at")
        return Response(OrderSerializer(qs, many=True).data)

    def create(self, request):
        serializer = OrderSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            total_price = serializer.validated_data["quantity"] * serializer.validated_data["unit_price"]
            serializer.save(total_price=total_price)
            return Response(data=serializer.data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None):
        order = get_object_or_404(Order, tracking_code=pk)
        return Response(OrderSerializer(order).data)

    def update(self, request, pk=None):
        order = get_object_or_404(Order, tracking_code=pk)
        serializer = OrderSerializer(instance=order, data=request.data)
        if serializer.is_valid(raise_exception=True):
            total_price = serializer.validated_data["quantity"] * serializer.validated_data["unit_price"]
            serializer.save(total_price=total_price)
            return Response(serializer.data, status=status.HTTP_200_OK)

    def partial_update(self, request, pk=None):
        order = get_object_or_404(Order, tracking_code=pk)
        serializer = OrderSerializer(instance=order, data=request.data, partial=True)
        order = get_object_or_404(Order, tracking_code=pk)
        if serializer.is_valid(raise_exception=True):
            quantity = serializer.validated_data.get("quantity", order.quantity)

            unit_price = serializer.validated_data.get("unit_price", order.unit_price)

            total_price = quantity * unit_price
            serializer.save(total_price=total_price)
            return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, pk=None):
        order = get_object_or_404(Order, tracking_code=pk)
        order.delete()
        return Response(data=None, status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"], url_path="total_price")
    def total_price(self, request, pk=None):
        order = get_object_or_404(Order, tracking_code=pk)
        return Response(data={"total_price": order.total_price})

    @action(detail=False, methods=["get"], url_path="count-all")
    def count_all(self, request):
        count = Order.objects.count()
        return Response(data={"count": count})