from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Order
from .services import charge_payment


class CheckoutAPIView(APIView):
    def post(self, request):
        item_name = request.data.get("item_name", "").strip()
        quantity = request.data.get("quantity")
        unit_price = request.data.get("unit_price")
        card_token = request.data.get("card_token", "")

        if not item_name or not quantity or not unit_price or not card_token:
            return Response({"detail": "invalid payload"}, status=status.HTTP_400_BAD_REQUEST)

        total_price = int(quantity) * int(unit_price)
        order = Order.objects.create(
            item_name=item_name,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            status="pending",
        )

        try:
            result = charge_payment(total_price, card_token)
        except Exception:
            order.status = "failed"
            order.save(update_fields=["status"])
            return Response({"status": "failed"}, status=status.HTTP_502_BAD_GATEWAY)

        order.status = "paid"
        order.payment_ref = result.get("ref_id", "")
        order.save(update_fields=["status", "payment_ref"])

        return Response(
            {
                "status": "paid",
                "order_id": order.id,
                "payment_ref": order.payment_ref,
            },
            status=status.HTTP_200_OK,
        )
