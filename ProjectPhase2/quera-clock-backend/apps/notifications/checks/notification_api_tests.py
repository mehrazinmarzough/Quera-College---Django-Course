from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User
from apps.notifications.models import Notification
from apps.notifications.services import create_notification


class NotificationAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            mobile="09123456789",
            password="testpassword123",
        )
        self.other_user = User.objects.create_user(
            mobile="09987654321",
            password="testpassword123",
        )

        self.client.force_authenticate(user=self.user)

        self.list_url = reverse("notification-list")
        self.unread_count_url = reverse("notifications-unread-count")

    def test_create_notification_service_creates_notification(self):
        notification = create_notification(
            user=self.user,
            title="Test notification",
            body="This is a test notification.",
        )

        self.assertEqual(notification.user, self.user)
        self.assertEqual(notification.title, "Test notification")
        self.assertEqual(notification.body, "This is a test notification.")

        self.assertTrue(
            Notification.objects.filter(
                pk=notification.pk,
                user=self.user,
                title="Test notification",
                body="This is a test notification.",
            ).exists()
        )

    def test_list_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_returns_only_current_user_notifications(self):
        create_notification(
            user=self.user,
            title="My notification",
            body="For current user",
        )

        create_notification(
            user=self.other_user,
            title="Other notification",
            body="For another user",
        )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data["notifications"]

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["title"], "My notification")

    def test_mark_read_marks_current_user_notification(self):
        notification = create_notification(
            user=self.user,
            title="Unread notification",
            body="Read me",
        )

        url = reverse(
            "notifications-mark-read",
            kwargs={"pk": notification.pk},
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        notification.refresh_from_db()

        self.assertTrue(notification.is_read)

    def test_unread_count_counts_current_user_only(self):
        create_notification(
            user=self.user,
            title="Unread 1",
            body="Current user",
        )

        create_notification(
            user=self.user,
            title="Unread 2",
            body="Current user",
        )

        read_notification = create_notification(
            user=self.user,
            title="Read",
            body="Current user",
        )
        read_notification.is_read = True
        read_notification.save(update_fields=["is_read"])

        create_notification(
            user=self.other_user,
            title="Other unread 1",
            body="Other user",
        )

        create_notification(
            user=self.other_user,
            title="Other unread 2",
            body="Other user",
        )

        response = self.client.get(self.unread_count_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["unread_count"], 2)