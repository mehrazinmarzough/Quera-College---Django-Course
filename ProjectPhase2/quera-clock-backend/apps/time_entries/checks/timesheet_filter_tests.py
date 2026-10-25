from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.time_entries.models import TimeEntry
from apps.projects.models import Project
from apps.workspaces.models import Workspace

User = get_user_model()


class TimesheetFilterChecks(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            mobile="1",
            password="pass",
        )
        self.other_user = User.objects.create_user(
            mobile="2",
            password="pass",
        )
        self.client.force_authenticate(user=self.user)

        self.workspace = Workspace.objects.create(
            name="Workspace 1",
            owner=self.user,
        )
        self.other_workspace = Workspace.objects.create(
            name="Workspace 2",
            owner=self.user,
        )

        self.project = Project.objects.create(
            name="Backend Project",
            workspace=self.workspace,
        )
        self.other_project = Project.objects.create(
            name="Frontend Project",
            workspace=self.workspace,
        )
        self.other_workspace_project = Project.objects.create(
            name="Other Workspace Project",
            workspace=self.other_workspace,
        )

        self.now = timezone.now().replace(microsecond=0)

        self.entry = TimeEntry.objects.create(
            user=self.user,
            workspace=self.workspace,
            project=self.project,
            description="Implement authentication",
            start_time=self.now - timedelta(hours=3),
            end_time=self.now - timedelta(hours=2),
        )

        self.running_entry = TimeEntry.objects.create(
            user=self.user,
            workspace=self.workspace,
            project=self.other_project,
            description="Fix frontend bugs",
            start_time=self.now - timedelta(hours=1),
            end_time=None,
        )

        self.other_workspace_entry = TimeEntry.objects.create(
            user=self.user,
            workspace=self.other_workspace,
            project=self.other_workspace_project,
            description="Workspace task",
            start_time=self.now - timedelta(minutes=30),
            end_time=self.now,
        )

        self.other_user_entry = TimeEntry.objects.create(
            user=self.other_user,
            workspace=self.workspace,
            project=self.project,
            description="Other user's task",
            start_time=self.now - timedelta(minutes=10),
            end_time=self.now,
        )

    def get_queryset_ids(self, **params):
        response = self.client.get(
            "/api/time-entries/",
            params,
        )
        self.assertEqual(response.status_code, 200)

        return set(
            TimeEntry.objects.filter(
                id__in=[
                    item["id"]
                    for group in response.data["groups"]
                    for day in group["days"]
                    for item in day["entries"]
                ]
            ).values_list("id", flat=True)
        )

    def test_project_filter(self):
        ids = self.get_queryset_ids(project=self.project.pk)

        self.assertEqual(ids, {self.entry.pk})

    def test_project_id_filter(self):
        ids = self.get_queryset_ids(project_id=self.other_project.pk)

        self.assertEqual(ids, {self.running_entry.pk})

    def test_workspace_filter(self):
        ids = self.get_queryset_ids(workspace=self.workspace.pk)

        self.assertEqual(
            ids,
            {self.entry.pk, self.running_entry.pk},
        )

    def test_search_filter(self):
        ids = self.get_queryset_ids(search="authentication")

        self.assertEqual(ids, {self.entry.pk})

    def test_search_is_case_insensitive(self):
        ids = self.get_queryset_ids(search="BACKEND")

        self.assertEqual(ids, {self.entry.pk})

    def test_running_status_filter(self):
        ids = self.get_queryset_ids(status="running")

        self.assertEqual(ids, {self.running_entry.pk})

    def test_ended_status_filter(self):
        ids = self.get_queryset_ids(status="ended")

        self.assertEqual(
            ids,
            {self.entry.pk, self.other_workspace_entry.pk},
        )

    def test_started_after_filter(self):
        threshold = self.now - timedelta(hours=2)

        ids = self.get_queryset_ids(
            started_after=threshold.isoformat(),
        )

        self.assertEqual(
            ids,
            {self.running_entry.pk, self.other_workspace_entry.pk},
        )

    def test_started_before_filter(self):
        threshold = self.now - timedelta(hours=2)

        ids = self.get_queryset_ids(
            started_before=threshold.isoformat(),
        )

        self.assertEqual(ids, {self.entry.pk})

    def test_user_can_only_see_own_entries(self):
        ids = self.get_queryset_ids()

        self.assertNotIn(self.other_user_entry.pk, ids)

    def test_ordering_by_start_time(self):
        response = self.client.get(
            "/api/time-entries/",
            {"ordering": "-start_time"},
        )

        self.assertEqual(response.status_code, 200)

        entries = [
            entry
            for group in response.data["groups"]
            for day in group["days"]
            for entry in day["entries"]
        ]

        start_times = [entry["start_time"] for entry in entries]

        self.assertEqual(start_times, sorted(start_times, reverse=True))