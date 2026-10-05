from celery import shared_task
from django.contrib.auth import get_user_model

from apps.notifications.services import create_notification


@shared_task
def create_notification_task(user_id, title, body=""):
    User = get_user_model()
    user = User.objects.get(pk=user_id)

    notification = create_notification(user=user, title=title, body=body)
    return str(notification.pk)

