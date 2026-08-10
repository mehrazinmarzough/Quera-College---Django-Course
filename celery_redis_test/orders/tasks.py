import time
from celery import shared_task


@shared_task
def send_confirmation_email(order_id):
    print(f"Sending email for order {order_id}...")
    time.sleep(3)
    print(f"Email sent for order {order_id}")
    return f"Email sent for order {order_id}"
