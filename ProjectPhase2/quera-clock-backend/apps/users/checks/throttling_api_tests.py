from django.core.cache import cache
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.api.throttles import AuthRateThrottle
from apps.users.api.views import LoginAPIView, RegisterAPIView
from apps.users.models import User


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class ThrottlingAPIChecks(APITestCase):
    def setUp(self):
        cache.clear()

        self.user = User.objects.create_user(
            mobile="09123456789",
            password="TestPassword123",
        )

    def test_auth_throttle_scope_is_auth(self):
        self.assertEqual(AuthRateThrottle.scope, "auth")

    def test_register_view_uses_auth_throttle(self):
        self.assertIn(AuthRateThrottle, RegisterAPIView.throttle_classes)

    def test_login_view_uses_auth_throttle(self):
        self.assertIn(AuthRateThrottle, LoginAPIView.throttle_classes)

    def test_auth_throttle_rate_is_configured(self):
        self.assertEqual(
            AuthRateThrottle().get_rate(),
            "10/minute",
        )

    def test_login_is_throttled_after_limit(self):
        cache.clear()

        url = "/api/users/login/"
        data = {
            "mobile": "09123456789",
            "password": "TestPassword123",
        }

        # The configured auth rate is 10 requests/minute.
        for _ in range(10):
            response = self.client.post(url, data, format="json")

            self.assertNotEqual(
                response.status_code,
                status.HTTP_429_TOO_MANY_REQUESTS,
            )

        response = self.client.post(url, data, format="json")

        self.assertEqual(
            response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS,
        )