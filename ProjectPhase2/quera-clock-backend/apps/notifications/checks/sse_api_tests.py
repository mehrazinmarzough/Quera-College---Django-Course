import json

from django.core.cache import cache
from django.http import StreamingHttpResponse
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from apps.notifications.models import Notification
from apps.users.models import User


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class SSEAPIChecks(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            password="testpass123",
            mobile="09111111111"
        )

        self.token_url = "/api/notifications/stream-token/"
        self.stream_url = "/api/notifications/stream/"

    def test_stream_token_requires_authentication(self):
        response = self.client.post(self.token_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_stream_token_is_created_for_current_user(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.token_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)
        self.assertIn("expires_in", response.data)

        token = response.data["token"]

        self.assertTrue(token)
        self.assertEqual(response.data["expires_in"], 300)

        cached_user_id = cache.get(f"notifications:sse:{token}")

        self.assertEqual(cached_user_id, str(self.user.id))

    def test_stream_rejects_invalid_token(self):
        response = self.client.get(
            self.stream_url,
            {"token": "invalid-token"},
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_stream_returns_streaming_response_for_valid_token(self):
        token = "valid-test-token"

        cache.set(
            f"notifications:sse:{token}",
            self.user.id,
            timeout=300,
        )

        response = self.client.get(
            self.stream_url,
            {"token": token},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response, StreamingHttpResponse)
        self.assertEqual(
            response["Content-Type"],
            "text/event-stream",
        )

    def test_stream_sends_notification_event(self):
        token = "valid-test-token"

        cache.set(
            f"notifications:sse:{token}",
            self.user.id,
            timeout=300,
        )

        notification = Notification.objects.create(
            user=self.user,
            event_type="system",
            title="Test notification",
            body="Test message",
            # level="info",
        )

        response = self.client.get(
            self.stream_url,
            {"token": token},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response, StreamingHttpResponse)

        first_chunk = next(iter(response.streaming_content)).decode()

        self.assertIn("event: notification", first_chunk)
        self.assertIn(str(notification.id), first_chunk)
        self.assertIn(notification.title, first_chunk)
        self.assertIn(notification.body, first_chunk)