from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.clients.models import Client
from apps.notifications.models import Notification
from apps.projects.models import Project
from apps.users.models import User
from apps.workspaces.models import Workspace, WorkspaceMembership


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class ProjectApiChecks(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            mobile="09120000001",
            password="testpass123",
        )
        self.member = User.objects.create_user(
            mobile="09120000002",
            password="testpass123",
        )
        self.other_owner = User.objects.create_user(
            mobile="09120000003",
            password="testpass123",
        )

        self.workspace = Workspace.objects.create(
            name="Main Workspace",
            owner=self.owner,
        )
        self.hidden_workspace = Workspace.objects.create(
            name="Hidden Workspace",
            owner=self.other_owner,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.member,
            role=WorkspaceMembership.Role.MEMBER,
            is_active=True,
        )

        self.client_obj = Client.objects.create(
            workspace=self.workspace,
            name="Main Client",
        )
        self.other_client = Client.objects.create(
            workspace=self.hidden_workspace,
            name="Other Client",
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name="Visible Project",
            client=self.client_obj,
        )
        self.hidden_project = Project.objects.create(
            workspace=self.hidden_workspace,
            name="Hidden Project",
            client=self.other_client,
        )

        self.list_url = reverse("projects-list")

    def test_owner_can_create_project(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.list_url,
            {
                "name": "New Project",
                "workspace": self.workspace.pk,
                "client": self.client_obj.pk,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Project.objects.filter(
                workspace=self.workspace,
                name="New Project",
                client=self.client_obj,
            ).exists()
        )

    def test_member_only_sees_visible_projects(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data.get("results", response.data)
        project_ids = {item["id"] for item in results}

        self.assertIn(self.project.pk, project_ids)
        self.assertNotIn(self.hidden_project.pk, project_ids)

    def test_client_must_belong_to_project_workspace(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.list_url,
            {
                "name": "Invalid Project",
                "workspace": self.workspace.pk,
                "client": self.other_client.pk,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            Project.objects.filter(name="Invalid Project").exists()
        )

    def test_archive_action_archives_project(self):
        self.client.force_authenticate(user=self.owner)

        archive_url = reverse(
            "projects-archive",
            kwargs={"pk": self.project.pk},
        )

        response = self.client.post(archive_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.project.refresh_from_db()
        self.assertTrue(self.project.is_archived)

    def test_project_creation_creates_notification(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.list_url,
            {
                "name": "Notification Project",
                "workspace": self.workspace.pk,
                "client": self.client_obj.pk,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(
            Notification.objects.filter(
                event_type="project_created",
            ).exists()
        )