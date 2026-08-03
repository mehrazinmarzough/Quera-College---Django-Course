from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from gateway.models import ApiKey


User = get_user_model()


class SampleAuthJWTTests(APITestCase):
    """تست نمونه (نسخه‌ی سبک‌تر)

    این فایل فقط چند تست ساده دارد تا کاربر برای چک کردن سریع کدها،
    مجبور نباشد کل تست‌های اصلی را اجرا کند.
    """

    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="pass1234")
        self.api_key = ApiKey.objects.create(user=self.user, key="ALICE-KEY-123")

    def test_can_get_jwt_tokens(self):
        resp = self.client.post(
            "/api/token/",
            {"username": "alice", "password": "pass1234"},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK, resp.data)
        self.assertIn("access", resp.data)
        self.assertIn("refresh", resp.data)

    def test_me_works_with_bearer_token(self):
        token_resp = self.client.post(
            "/api/token/",
            {"username": "alice", "password": "pass1234"},
            format="json",
        )
        self.assertEqual(token_resp.status_code, status.HTTP_200_OK, token_resp.data)

        access = token_resp.data["access"]
        resp = self.client.get("/api/me/", HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(resp.status_code, status.HTTP_200_OK, resp.data)
        self.assertEqual(resp.data, {"username": "alice"})

    def test_secure_works_with_api_key(self):
        resp = self.client.get("/api/secure/", HTTP_X_API_KEY=self.api_key.key)
        self.assertEqual(resp.status_code, status.HTTP_200_OK, resp.data)
        self.assertEqual(resp.data.get("username"), "alice")
        self.assertEqual(resp.data.get("auth_type"), "api_key")
