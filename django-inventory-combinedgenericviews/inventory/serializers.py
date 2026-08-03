from rest_framework import serializers

from .models import Product, Order


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "title", "price", "stock", "created_at"]
        read_only_fields = ["id", "created_at"]


class OrderListSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)

    class Meta:
        model = Order
        fields = [
            "tracking_code",
            "product",
            "product_title",
            "quantity",
            "total_price",
            "status",
            "created_at",
        ]
        read_only_fields = ["tracking_code", "total_price", "created_at", "product_title"]


class OrderDetailSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_price = serializers.IntegerField(source="product.price", read_only=True)

    class Meta:
        model = Order
        fields = [
            "tracking_code",
            "product",
            "product_title",
            "product_price",
            "quantity",
            "total_price",
            "status",
            "created_at",
        ]
        read_only_fields = ["tracking_code", "total_price", "created_at", "product_title", "product_price"]


class OrderCreateSerializer(serializers.ModelSerializer):
    # We keep output useful: after creation, we still want to show tracking_code and total_price.
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_price = serializers.IntegerField(source="product.price", read_only=True)

    class Meta:
        model = Order
        fields = [
            "tracking_code",
            "product",
            "product_title",
            "product_price",
            "quantity",
            "total_price",
            "status",
            "created_at",
        ]
        read_only_fields = ["tracking_code", "total_price", "created_at", "product_title", "product_price", "status"]


class OrderUpdateSerializer(serializers.ModelSerializer):
    # For update, we allow changing quantity and status, but still return a full representation.
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_price = serializers.IntegerField(source="product.price", read_only=True)

    class Meta:
        model = Order
        fields = [
            "tracking_code",
            "product",
            "product_title",
            "product_price",
            "quantity",
            "total_price",
            "status",
            "created_at",
        ]
        read_only_fields = ["tracking_code", "product", "total_price", "created_at", "product_title", "product_price"]
