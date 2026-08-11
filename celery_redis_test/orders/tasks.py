import time
from celery import shared_task
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)


@shared_task(bind=True, max_retries=3, autoretry_for=(Exception,), retry_backoff=True)
def send_order_email(self, order_id):
    from orders.models import Order
    order = Order.objects.get(id=order_id)

    logger.info(f"Sending email for order {order_id}")
    time.sleep(2)

    order.email_sent = True
    order.save(update_fields=["email_sent"])
    return {"order_id": order_id, "email": "sent"}


@shared_task(bind=True, max_retries=3, autoretry_for=(Exception,), retry_backoff=True)
def send_order_sms(self, order_id):
    from orders.models import Order
    order = Order.objects.get(id=order_id)

    logger.info(f"Sending SMS for order {order_id}")
    time.sleep(1)

    order.sms_sent = True
    order.save(update_fields=["sms_sent"])
    return {"order_id": order_id, "sms": "sent"}


@shared_task(bind=True, max_retries=3, autoretry_for=(Exception,), retry_backoff=True)
def generate_invoice(self, order_id):
    from orders.models import Order
    order = Order.objects.get(id=order_id)

    logger.info(f"Generating invoice for order {order_id}")
    time.sleep(3)

    order.invoice_generated = True
    order.save(update_fields=["invoice_generated"])
    return {"order_id": order_id, "invoice": "generated"}


@shared_task
def finalize_order(order_id):
    from orders.models import Order
    order = Order.objects.get(id=order_id)

    if order.email_sent and order.sms_sent and order.invoice_generated:
        order.status = "completed"
    else:
        order.status = "failed"

    order.save(update_fields=["status"])
    logger.info(f"Order {order_id} finalized with status: {order.status}")
    return {"order_id": order_id, "status": order.status}
