from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APITestCase

from apps.notifications.models import Notification
from apps.notifications.tasks import create_notification_task


User = get_user_model()


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class NotificationTaskChecks(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            password="testpass123",
            mobile="09111111111"
        )

    def test_task_creates_notification(self):
        pk = self.user.pk
        notification_id = create_notification_task(
            pk,
            "test_title",
            "test_body",
        )

        notification = Notification.objects.filter(
            pk=int(notification_id)
        ).first()

        self.assertIsNotNone(notification)

    def test_task_returns_notification_id(self):
        pk = self.user.pk
        notification_id = create_notification_task(
            pk,
            "test_title",
            "test_body",
        )

        self.assertEqual(
            Notification.objects.filter(pk=notification_id).count(),
            1,
        )

    def test_task_stores_body(self):
        pk = self.user.pk
        notification_id = create_notification_task(
            pk,
            "test_title",
            "test_body",
        )

        notification = Notification.objects.get(pk=notification_id)

        self.assertEqual(notification.body, "test_body")

    def test_task_delay_runs_in_development_eager_mode(self):
        result = create_notification_task.delay(
            self.user.pk,
            "test_title",
            "test_body",
        )

        notification = Notification.objects.filter(
            pk=int(result.result)
        ).first()

        self.assertIsNotNone(notification)

    def test_task_rejects_unknown_user(self):
        invalid_user_id = self.user.pk + 999999

        notification_count = Notification.objects.count()

        with self.assertRaises(User.DoesNotExist):
            create_notification_task(
                invalid_user_id,
                "test_title",
                "test_body",
            )

        self.assertEqual(
            Notification.objects.count(),
            notification_count,
        )