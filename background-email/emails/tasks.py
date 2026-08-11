import time
from celery import shared_task


@shared_task
def send_welcome_email(email):
    time.sleep(3)
    return f"Email sent to {email}"
