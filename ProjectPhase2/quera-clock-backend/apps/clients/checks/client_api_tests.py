from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.reverse import reverse

from apps.clients.models import Client
from apps.notifications.models import Notification
from apps.users.models import User
from apps.workspaces.models import Workspace, WorkspaceMembership


@override_settings(
    PASSWORD_HASHERS=[
        "django.contrib.auth.hashers.MD5PasswordHasher"
    ]
)
class ClientApiChecks(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            mobile="1",
            password="password123",
        )
        self.member = User.objects.create_user(
            mobile="2",
            password="password123",
        )
        self.other_owner = User.objects.create_user(
            mobile="3",
            password="password123",
        )

        self.workspace = Workspace.objects.create(
            name="Main Workspace",
            owner=self.owner,
        )
        self.hidden_workspace = Workspace.objects.create(
            name="Hidden Workspace",
            owner=self.other_owner,
        )

        WorkspaceMembership.objects.get_or_create(
            workspace=self.workspace,
            user=self.member,
            defaults={
                "role": "member",
                "is_active": True,
            },
        )

        self.client_list_url = reverse("clients-list")

    def create_client(self, workspace, name):
        return Client.objects.create(
            workspace=workspace,
            name=name,
        )

    def test_owner_can_create_client(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.client_list_url,
            {
                "workspace": self.workspace.id,
                "name": "New Client",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Client.objects.filter(
                workspace=self.workspace,
                name="New Client",
            ).exists()
        )

    def test_member_only_sees_visible_clients(self):
        visible_client = self.create_client(
            self.workspace,
            "Visible Client",
        )
        hidden_client = self.create_client(
            self.hidden_workspace,
            "Hidden Client",
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(self.client_list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data.get("results", response.data)
        returned_ids = {item["id"] for item in results}

        self.assertIn(visible_client.id, returned_ids)
        self.assertNotIn(hidden_client.id, returned_ids)

    def test_duplicate_name_is_rejected_in_workspace(self):
        self.create_client(self.workspace, "Duplicate Client")

        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.client_list_url,
            {
                "workspace": self.workspace.id,
                "name": "Duplicate Client",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_member_cannot_create_client_in_hidden_workspace(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            self.client_list_url,
            {
                "workspace": self.hidden_workspace.id,
                "name": "Unauthorized Client",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertFalse(
            Client.objects.filter(
                workspace=self.hidden_workspace,
                name="Unauthorized Client",
            ).exists()
        )

    def test_client_creation_creates_notification(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.client_list_url,
            {
                "workspace": self.workspace.id,
                "name": "Notified Client",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(
            Notification.objects.filter(
                event_type="client_created",
                user=self.owner,
            ).exists()
        )
