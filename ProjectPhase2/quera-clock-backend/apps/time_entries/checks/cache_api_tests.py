from datetime import timedelta

from django.core.cache import cache
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.time_entries.models import TimeEntry
from apps.users.models import User
from apps.workspaces.models import Workspace


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class CacheApiChecks(APITestCase):
    def setUp(self):
        cache.clear()

        self.user = User.objects.create(
            mobile="123",
            password="password123",
        )
        self.client.force_authenticate(user=self.user)

        self.workspace = Workspace.objects.create(
            name="Workspace 1",
            owner=self.user,
        )

        self.list_url = "/api/time-entries/"
        self.start_url = "/api/time-entries/start/"

    def test_timesheet_list_returns_cached_shape(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertIn("groups", response.data)

    def test_api_create_invalidates_cached_timesheet(self):
        initial_response = self.client.get(self.list_url)

        self.assertEqual(initial_response.status_code, 200)
        initial_total = initial_response.data["total_items"]

        start_time = timezone.now() - timedelta(minutes=30)
        end_time = timezone.now() - timedelta(minutes=15)

        response = self.client.post(
            self.start_url,
            {
                "workspace": self.workspace.pk,
                "description": "New time entry",
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        refreshed_response = self.client.get(self.list_url)

        self.assertEqual(refreshed_response.status_code, 200)
        self.assertEqual(
            refreshed_response.data["total_items"],
            initial_total + 1,
        )

    def test_user_cache_does_not_leak_between_users(self):
        TimeEntry.objects.create(
            user=self.user,
            workspace=self.workspace,
            description="First user's entry",
            start_time=timezone.now() - timedelta(hours=1),
            end_time=timezone.now() - timedelta(minutes=30),
        )

        first_response = self.client.get(self.list_url)

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(first_response.data["total_items"], 1)

        second_user = User.objects.create(
            mobile="234",
            password="password123",
        )

        second_workspace = Workspace.objects.create(
            name="Workspace 2",
            owner=second_user,
        )

        TimeEntry.objects.create(
            user=second_user,
            workspace=second_workspace,
            description="Second user's entry",
            start_time=timezone.now() - timedelta(hours=2),
            end_time=timezone.now() - timedelta(hours=1),
        )

        self.client.force_authenticate(user=second_user)

        second_response = self.client.get(self.list_url)

        self.assertEqual(second_response.status_code, 200)
        self.assertEqual(second_response.data["total_items"], 1)

    def test_cached_filtered_response_keeps_its_query_scope(self):
        TimeEntry.objects.create(
            user=self.user,
            workspace=self.workspace,
            description="Existing entry",
            start_time=timezone.now() - timedelta(hours=1),
            end_time=timezone.now() - timedelta(minutes=30),
        )

        unfiltered_response = self.client.get(self.list_url)

        self.assertEqual(unfiltered_response.status_code, 200)
        self.assertEqual(unfiltered_response.data["total_items"], 1)

        filtered_response = self.client.get(
            self.list_url,
            {"search": "missing"},
        )

        self.assertEqual(filtered_response.status_code, 200)
        self.assertEqual(filtered_response.data["total_items"], 0)

    def test_api_delete_invalidates_cached_timesheet(self):
        entry = TimeEntry.objects.create(
            user=self.user,
            workspace=self.workspace,
            description="Entry to delete",
            start_time=timezone.now() - timedelta(hours=1),
            end_time=timezone.now() - timedelta(minutes=30),
        )

        initial_response = self.client.get(self.list_url)

        self.assertEqual(initial_response.status_code, 200)
        initial_total = initial_response.data["total_items"]
        self.assertEqual(initial_total, 1)

        delete_url = f"/api/time-entries/{entry.pk}/"

        delete_response = self.client.delete(delete_url)

        self.assertIn(delete_response.status_code, (200, 204))

        refreshed_response = self.client.get(self.list_url)

        self.assertEqual(refreshed_response.status_code, 200)
        self.assertEqual(
            refreshed_response.data["total_items"],
            initial_total - 1,
        )