from django.test import TestCase
from django.urls import reverse

from rest_framework.test import APIClient

from radio.models import Host, Episode


class RadioModelSerializerAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.hosts_url = reverse("radio:host_list_create")
        self.episodes_url = reverse("radio:episode_list_create")

    def _create_host(self, **overrides):
        payload = {
            "name": "Sara",
            "email": "sara@example.com",
        }
        payload.update(overrides)
        return self.client.post(self.hosts_url, payload, format="json")

    def _create_episode(self, host_id, **overrides):
        payload = {
            "title": "A very very long episode title",
            "host": host_id,
            "duration_seconds": 120,
            "level": "beginner",
            "token": "SECRET123",
        }
        payload.update(overrides)
        return self.client.post(self.episodes_url, payload, format="json")

    def test_create_valid_host_returns_201_and_output_hides_email(self):
        res = self._create_host()
        self.assertEqual(res.status_code, 201)

        data = res.json()
        self.assertIn("id", data)
        self.assertEqual(data["name"], "Sara")
        self.assertIn("joined_at", data)
        self.assertIn("episodes_count", data)
        self.assertEqual(data["episodes_count"], 0)

        self.assertNotIn("email", data)

        self.assertTrue(Host.objects.filter(email="sara@example.com").exists())

    def test_duplicate_host_email_returns_400(self):
        self._create_host()
        res = self._create_host(name="Nima")
        self.assertEqual(res.status_code, 400)
        self.assertIn("email", res.json())

    def test_create_valid_episode_returns_201_and_output_contains_derived_fields(self):
        host_res = self._create_host()
        host_id = host_res.json()["id"]

        res = self._create_episode(host_id)
        self.assertEqual(res.status_code, 201)

        data = res.json()
        self.assertIn("id", data)
        self.assertEqual(data["host"], host_id)
        self.assertEqual(data["host_name"], "Sara")
        self.assertEqual(data["duration_seconds"], 120)
        self.assertEqual(data["level"], "beginner")
        self.assertIn("created_at", data)

        self.assertIn("is_long_title", data)
        self.assertTrue(data["is_long_title"])

        # token/secret_token must never be exposed
        self.assertNotIn("token", data)
        self.assertNotIn("secret_token", data)

        self.assertTrue(Episode.objects.filter(host_id=host_id).exists())

    def test_get_hosts_list_includes_correct_episodes_count(self):
        h1 = self._create_host(email="h1@example.com", name="H1").json()["id"]
        h2 = self._create_host(email="h2@example.com", name="H2").json()["id"]

        self._create_episode(h1, title="Episode 1", token="T1")
        self._create_episode(h1, title="Episode 2", token="T2")
        self._create_episode(h2, title="Episode 3", token="T3")

        res = self.client.get(self.hosts_url)
        self.assertEqual(res.status_code, 200)

        data = res.json()
        by_id = {item["id"]: item for item in data}
        self.assertEqual(by_id[h1]["episodes_count"], 2)
        self.assertEqual(by_id[h2]["episodes_count"], 1)
        self.assertNotIn("email", by_id[h1])

    def test_get_episodes_list_includes_host_name_and_is_long_title(self):
        host_id = self._create_host().json()["id"]
        self._create_episode(host_id, title="Short title", token="X1")
        self._create_episode(host_id, title="This title is definitely long", token="X2")

        res = self.client.get(self.episodes_url)
        self.assertEqual(res.status_code, 200)

        data = res.json()
        self.assertEqual(len(data), 2)
        for item in data:
            self.assertEqual(item["host"], host_id)
            self.assertEqual(item["host_name"], "Sara")
            self.assertIn("is_long_title", item)
            self.assertNotIn("token", item)
            self.assertNotIn("secret_token", item)

        # check computed value is correct for at least one
        short = next(i for i in data if i["title"] == "Short title")
        long_ = next(i for i in data if i["title"] == "This title is definitely long")
        self.assertFalse(short["is_long_title"])
        self.assertTrue(long_["is_long_title"])