from rest_framework import serializers
from .models import Order

class OrderSerializer(serializers.ModelSerializer):
    # allow blank so we can raise our own message for whitespace-only values
    item_name = serializers.CharField(allow_blank=True)
    quantity = serializers.IntegerField(min_value=1)
    unit_price = serializers.IntegerField(min_value=1)

    class Meta:
        model = Order
        fields = ["tracking_code", "item_name", "quantity", "unit_price", "total_price", "created_at"]
        read_only_fields = ["tracking_code", "total_price", "created_at"]

    def validate_item_name(self, value: str) -> str:
        if not value.strip():
            raise serializers.ValidationError("Item name cannot be blank.")
        return value
