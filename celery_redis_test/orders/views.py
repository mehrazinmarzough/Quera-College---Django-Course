from django.http import JsonResponse
from django.views.decorators.http import require_POST
from celery import chord
from orders.models import Order
from orders.tasks import (
    send_order_email,
    send_order_sms,
    generate_invoice,
    finalize_order,
)


@require_POST
def place_order(request):
    order = Order.objects.create(
        user=request.user,
        total=request.POST.get("total", 0),
        status="processing",
    )

    parallel_tasks = [
        send_order_email.s(order.id),
        send_order_sms.s(order.id),
        generate_invoice.s(order.id),
    ]

    chord(parallel_tasks)(finalize_order.si(order.id))

    return JsonResponse(
        {
            "status": "processing",
            "order_id": order.id,
            "message": "Order is being processed",
        }
    )
