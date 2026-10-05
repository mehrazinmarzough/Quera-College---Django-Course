from datetime import timedelta
from django.utils import timezone
from celery import shared_task
from django.contrib.auth import get_user_model

from apps.notifications.models import Notification
from apps.notifications.services import create_notification


@shared_task
def create_notification_task(user_id, title, body=""):
    User = get_user_model()
    user = User.objects.get(pk=user_id)

    notification = create_notification(user=user, title=title, body=body)
    return str(notification.pk)


@shared_task
def cleanup_read_notifications(days=30):
    cutoff_time = timezone.now() - timedelta(days=days)
    notifications = Notification.objects.filter(is_read=True, updated_at__lte=cutoff_time)
    deleted_count = notifications.count()
    notifications.update(is_deleted=True)

    return deleted_count
