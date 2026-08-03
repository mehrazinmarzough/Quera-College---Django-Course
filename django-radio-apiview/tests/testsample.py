from django.test import TestCase
from django.urls import reverse

from unittest.mock import patch

from rest_framework.test import APIClient

from radio.models import Host, Episode


class RadioAPIViewTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.hosts_url = reverse("radio:hosts")
        self.episodes_url = reverse("radio:episodes")

        self.host = Host.objects.create(name="Ali", email="ali@example.com")
        self.host2 = Host.objects.create(name="Sara", email="sara@example.com")

        self.episode = Episode.objects.create(
            title="A very long episode title",
            host=self.host,
            duration_seconds=120,
            level=Episode.LEVEL_BEGINNER,
            secret_token="tok_123",
        )

    def test_get_hosts_list_returns_200_and_host_fields(self):
        res = self.client.get(self.hosts_url)
        self.assertEqual(res.status_code, 200)

        data = res.json()
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 2)

        first = data[0]
        self.assertIn("id", first)
        self.assertIn("name", first)
        self.assertIn("joined_at", first)
        self.assertIn("episodes_count", first)
        self.assertNotIn("email", first)

    def test_post_hosts_creates_host_returns_201_with_message_and_data(self):
        payload = {"name": "Mina", "email": "mina@example.com"}
        res = self.client.post(self.hosts_url, payload, format="json")
        self.assertEqual(res.status_code, 201)

        body = res.json()
        self.assertEqual(body["message"], "Host created successfully")
        self.assertIn("data", body)

        data = body["data"]
        self.assertIn("id", data)
        self.assertEqual(data["name"], "Mina")
        self.assertNotIn("email", data)
        self.assertIn("joined_at", data)
        self.assertEqual(data["episodes_count"], 0)

        self.assertTrue(Host.objects.filter(email="mina@example.com").exists())

    def test_get_episodes_list_returns_200_and_episode_fields(self):
        res = self.client.get(self.episodes_url)
        self.assertEqual(res.status_code, 200)

        data = res.json()
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 1)

        ep = data[0]
        self.assertEqual(ep["id"], self.episode.id)
        self.assertEqual(ep["host"], self.host.id)
        self.assertEqual(ep["host_name"], self.host.name)
        self.assertEqual(ep["duration_seconds"], 120)
        self.assertEqual(ep["level"], Episode.LEVEL_BEGINNER)
        self.assertTrue(ep["is_long_title"])
        self.assertIn("created_at", ep)
        self.assertNotIn("token", ep)

    def test_post_episodes_creates_episode_returns_201_with_message_and_data(self):
        payload = {
            "title": "Short title",
            "host": self.host2.id,
            "duration_seconds": 60,
            "level": Episode.LEVEL_ADVANCED,
            "token": "tok_new",
        }
        res = self.client.post(self.episodes_url, payload, format="json")
        self.assertEqual(res.status_code, 201)

        body = res.json()
        self.assertEqual(body["message"], "Episode created successfully")
        data = body["data"]

        self.assertIn("id", data)
        self.assertEqual(data["title"], "Short title")
        self.assertEqual(data["host"], self.host2.id)
        self.assertEqual(data["host_name"], self.host2.name)
        self.assertEqual(data["duration_seconds"], 60)
        self.assertEqual(data["level"], Episode.LEVEL_ADVANCED)
        self.assertFalse(data["is_long_title"])
        self.assertIn("created_at", data)
        self.assertNotIn("token", data)

        obj = Episode.objects.get(id=data["id"])
        self.assertEqual(obj.secret_token, "tok_new")

    def test_get_episode_detail_returns_200(self):
        url = reverse("radio:episode_detail", kwargs={"id": self.episode.id})
        res = self.client.get(url)
        self.assertEqual(res.status_code, 200)

        data = res.json()
        self.assertEqual(data["id"], self.episode.id)
        self.assertEqual(data["title"], self.episode.title)
        self.assertEqual(data["host"], self.host.id)
        self.assertEqual(data["host_name"], self.host.name)

    def test_get_episode_detail_not_found_returns_404(self):
        url = reverse("radio:episode_detail", kwargs={"id": 999})
        res = self.client.get(url)
        self.assertEqual(res.status_code, 404)