from datetime import timedelta

from django.core.cache import cache
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse

from apps.time_entries.models import TimeEntry
from apps.users.models import User
from apps.workspaces.models import Workspace


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class TimesheetApiChecks(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            mobile="09123456789",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

        self.workspace = Workspace.objects.create(
            name="Test Workspace",
            owner=self.user
        )

    def create_time_entry(self, start_time, end_time, description="Work"):
        return TimeEntry.objects.create(
            user=self.user,
            workspace=self.workspace,
            description=description,
            start_time=start_time,
            end_time=end_time,
        )

    def test_list_returns_groups(self):
        now = timezone.now()
        self.create_time_entry(
            start_time=now - timedelta(hours=2),
            end_time=now - timedelta(hours=1),
        )

        response = self.client.get(reverse("time-entries-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("groups", response.data)
        self.assertNotIn("results", response.data)

    def test_grouped_endpoint_returns_groups(self):
        now = timezone.now()
        self.create_time_entry(
            start_time=now - timedelta(hours=2),
            end_time=now - timedelta(hours=1),
        )

        self.assertEqual(TimeEntry.objects.count(), 1)
        self.assertEqual(
            TimeEntry.objects.filter(user=self.user).count(),
            1,
        )
        self.assertEqual(
            TimeEntry.objects.visible_to(self.user).count(),
            1,
        )

        response = self.client.get(reverse("time-entries-grouped"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("groups", response.data)
        self.assertIn("days", response.data["groups"][0])
        self.assertIn("entries", response.data["groups"][0]["days"][0])

    def test_total_ms_uses_duration(self):
        start_time = timezone.now() - timedelta(hours=2)
        end_time = start_time + timedelta(minutes=30)

        self.create_time_entry(
            start_time=start_time,
            end_time=end_time,
        )

        response = self.client.get(reverse("time-entries-grouped"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        group = response.data["groups"][0]
        self.assertEqual(group["total_ms"], 30 * 60 * 1000)
        self.assertEqual(
            group["days"][0]["total_ms"],
            30 * 60 * 1000,
        )

    def test_empty_timesheet_returns_empty_groups(self):
        response = self.client.get(reverse("time-entries-grouped"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["groups"], [])
        self.assertEqual(response.data["current_page_items_count"], 0)
        self.assertEqual(response.data["total_items"], 0)

    def test_group_key_is_entry_date(self):
        start_time = timezone.now().replace(
            year=2026,
            month=5,
            day=30,
            hour=10,
            minute=15,
            second=0,
            microsecond=0,
        )

        self.create_time_entry(
            start_time=start_time,
            end_time=start_time + timedelta(hours=1),
        )

        response = self.client.get(reverse("time-entries-grouped"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        group = response.data["groups"][0]
        expected_date = start_time.date().isoformat()

        self.assertEqual(group["key"], expected_date)
        self.assertEqual(group["week_start"], expected_date)
        self.assertEqual(group["week_end"], expected_date)
        self.assertEqual(group["days"][0]["key"], expected_date)
        self.assertEqual(group["days"][0]["date"], expected_date)