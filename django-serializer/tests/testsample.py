from django.test import TestCase
from django.urls import reverse

from rest_framework.test import APIClient

from accounts.models import UserProfile


class SampleTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.create_url = reverse("accounts:profile_create")

    def _create_profile(self, **overrides):
        payload = {
            "username": "ali_1",
            "email": "ali@example.com",
            "age": 20,
            "bio": "I like backend development.",
        }
        payload.update(overrides)
        return self.client.post(self.create_url, payload, format="json")

    def test_profile_create_endpoint_covers_success_and_common_validation(self):
        # 1) create success
        res = self._create_profile()
        self.assertEqual(res.status_code, 201)

        data = res.json()
        self.assertIn("id", data)
        self.assertEqual(data["username"], "ali_1")
        self.assertEqual(data["email"], "ali@example.com")
        self.assertEqual(data["age"], 20)
        self.assertEqual(data["bio"], "I like backend development.")
        self.assertEqual(data["is_active"], True)
        self.assertTrue(UserProfile.objects.filter(username="ali_1").exists())

        # 2) invalid username format
        res = self._create_profile(username="ali!")  # length ok, invalid char
        self.assertEqual(res.status_code, 400)
        data = res.json()
        self.assertIn("username", data)
        self.assertEqual(
            data["username"][0],
            "نام کاربری باید حداقل ۳ کاراکتر باشد و فقط شامل حروف انگلیسی، عدد و زیرخط (_) باشد.",
        )

        # 3) duplicate username
        res = self._create_profile(username="ali_1", email="other@example.com")
        self.assertEqual(res.status_code, 400)
        data = res.json()
        self.assertIn("username", data)
        self.assertEqual(data["username"][0], "این نام کاربری قبلاً استفاده شده است.")

        # 4) age<18 requires bio min 10 chars
        res = self._create_profile(username="teen_1", email="t@example.com", age=15, bio="short")
        self.assertEqual(res.status_code, 400)
        data = res.json()
        self.assertIn("bio", data)
        self.assertEqual(
            data["bio"][0],
            "برای کاربران زیر ۱۸ سال، بیوگرافی حداقل ۱۰ کاراکتر الزامی است.",
        )

    def test_profile_detail_endpoint_covers_get_and_partial_update_behaviors(self):
        profile = UserProfile.objects.create(
            username="mmd_7",
            email="mmd@example.com",
            age=30,
            bio="Old bio",
        )
        url = reverse("accounts:profile_detail", args=[profile.id])

        # 1) GET returns serialized data
        res = self.client.get(url)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["id"], profile.id)
        self.assertEqual(data["username"], "mmd_7")
        self.assertEqual(data["email"], "mmd@example.com")
        self.assertEqual(data["age"], 30)
        self.assertEqual(data["bio"], "Old bio")
        self.assertEqual(data["is_active"], True)

        # 2) PATCH updates only sent fields
        res = self.client.patch(url, {"bio": "New bio content"}, format="json")
        self.assertEqual(res.status_code, 200)
        profile.refresh_from_db()
        self.assertEqual(profile.bio, "New bio content")
        self.assertEqual(profile.username, "mmd_7")

        # 3) PATCH empty payload => 400 non_field_errors
        res = self.client.patch(url, {}, format="json")
        self.assertEqual(res.status_code, 400)
        data = res.json()
        self.assertIn("non_field_errors", data)
        self.assertEqual(data["non_field_errors"][0], "حداقل یک فیلد باید ارسال شود.")

        # 4) PATCH making age under 18 should validate final bio (existing bio too short/empty)
        profile.bio = ""
        profile.save()
        res = self.client.patch(url, {"age": 15}, format="json")
        self.assertEqual(res.status_code, 400)
        data = res.json()
        self.assertIn("bio", data)
        self.assertEqual(
            data["bio"][0],
            "برای کاربران زیر ۱۸ سال، بیوگرافی حداقل ۱۰ کاراکتر الزامی است.",
        )
