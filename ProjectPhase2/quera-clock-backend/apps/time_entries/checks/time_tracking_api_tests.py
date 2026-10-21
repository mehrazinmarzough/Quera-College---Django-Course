
from datetime import timedelta

from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from django.urls import reverse

from apps.tags.models import Tag
from apps.time_entries.models import TimeEntry
from apps.users.models import User
from apps.workspaces.models import Workspace, WorkspaceMembership


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class TimeTrackingApiChecks(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            mobile="09123456789",
            password="test-password",
        )
        self.workspace = Workspace.objects.create(name="Test Workspace", owner=self.user)

        self.client.force_authenticate(user=self.user)

        self.list_url = reverse("time-entries-list")
        self.start_url = reverse("time-entries-start")
        self.running_url = reverse("time-entries-running")

    def test_start_action_creates_running_entry(self):
        response = self.client.post(
            self.start_url,
            {"workspace": self.workspace.pk},
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        entry = TimeEntry.objects.get(pk=response.data["id"])

        self.assertEqual(entry.user, self.user)
        self.assertEqual(entry.workspace, self.workspace)
        self.assertIsNotNone(entry.start_time)
        self.assertIsNone(entry.end_time)

    def test_running_action_returns_current_timer(self):
        entry = TimeEntry.objects.create(
            user=self.user,
            workspace=self.workspace,
            start_time=timezone.now() - timedelta(minutes=5),
            end_time=None,
        )

        response = self.client.get(self.running_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], entry.pk)

    def test_stop_action_ends_timer(self):
        start_time = timezone.now() - timedelta(minutes=10)
        end_time = timezone.now()

        entry = TimeEntry.objects.create(
            user=self.user,
            workspace=self.workspace,
            start_time=start_time,
            end_time=None,
        )

        response = self.client.post(
            reverse("time-entries-stop", kwargs={"pk": entry.pk}),
            {"end_time": end_time.isoformat()},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        entry.refresh_from_db()

        self.assertIsNotNone(entry.end_time)
        self.assertIsNotNone(entry.duration)
        self.assertGreater(entry.duration, timedelta(0))

    def test_manual_entry_rejects_invalid_time_range(self):
        start_time = timezone.now()
        end_time = start_time - timedelta(minutes=1)

        response = self.client.post(
            self.list_url,
            {
                "workspace": self.workspace.pk,
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "description": "Invalid time range",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("end_time", response.data)

    def test_manual_entry_can_attach_tags(self):
        tag = Tag.objects.create(
            workspace=self.workspace,
            name="Development",
        )

        response = self.client.post(
            self.list_url,
            {
                "workspace": self.workspace.pk,
                "start_time": timezone.now().isoformat(),
                "end_time": (timezone.now() + timedelta(hours=1)).isoformat(),
                "description": "Development task",
                "tags": [tag.pk],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        entry = TimeEntry.objects.get(pk=response.data["id"])

        self.assertEqual(entry.user, self.user)
        self.assertIn(tag, entry.tags.all())
