from rest_framework import serializers
from .models import Product, Order, Note


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "title", "price", "stock", "created_at"]


class OrderListSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)

    class Meta:
        model = Order
        fields = ["tracking_code", "product", "product_title", "quantity", "total_price", "status", "created_at"]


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


class OrderCreateSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_price = serializers.IntegerField(source="product.price", read_only=True)
    tracking_code = serializers.CharField(read_only=True)
    total_price = serializers.IntegerField(read_only=True)
    status = serializers.CharField(read_only=True)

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
        read_only_fields = ["created_at"]


class OrderUpdateSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_price = serializers.IntegerField(source="product.price", read_only=True)
    tracking_code = serializers.CharField(read_only=True)
    total_price = serializers.IntegerField(read_only=True)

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
        read_only_fields = ["product", "created_at"]


class NoteSerializer(serializers.ModelSerializer):
    order_code = serializers.SlugRelatedField(
        source="order",
        slug_field="tracking_code",
        queryset=Order.objects.all(),
    )

    class Meta:
        model = Note
        fields = ["id", "order_code", "text", "created_at"]
        read_only_fields = ["created_at"]
