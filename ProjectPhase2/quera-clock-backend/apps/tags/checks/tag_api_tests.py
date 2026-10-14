from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.notifications.models import Notification
from apps.tags.models import Tag
from apps.users.models import User
from apps.workspaces.models import Workspace, WorkspaceMembership


@override_settings(
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"]
)
class TagApiChecks(APITestCase):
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

        WorkspaceMembership.objects.get_or_create(
            workspace=self.workspace,
            user=self.member,
            defaults={"role": "member", "is_active": True},
        )

        self.client.force_authenticate(user=self.owner)

        self.tags_url = reverse("tags-list")

    def test_owner_can_create_tag(self):
        response = self.client.post(
            self.tags_url,
            {
                "name": "Urgent",
                "workspace": self.workspace.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Tag.objects.filter(
                name="Urgent",
                workspace=self.workspace,
            ).exists()
        )

    def test_member_only_sees_visible_tags(self):
        visible_tag = Tag.objects.create(
            name="Visible",
            workspace=self.workspace,
        )
        hidden_tag = Tag.objects.create(
            name="Hidden",
            workspace=self.hidden_workspace,
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get(self.tags_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data.get("results", response.data)
        returned_ids = {tag["id"] for tag in results}

        self.assertIn(visible_tag.id, returned_ids)
        self.assertNotIn(hidden_tag.id, returned_ids)

    def test_duplicate_name_is_rejected_in_workspace(self):
        Tag.objects.create(
            name="Urgent",
            workspace=self.workspace,
        )

        response = self.client.post(
            self.tags_url,
            {
                "name": "Urgent",
                "workspace": self.workspace.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_member_cannot_create_tag_in_hidden_workspace(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            self.tags_url,
            {
                "name": "Unauthorized Tag",
                "workspace": self.hidden_workspace.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            Tag.objects.filter(
                name="Unauthorized Tag",
                workspace=self.hidden_workspace,
            ).exists()
        )

    def test_tag_creation_creates_notification(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.tags_url,
            {
                "name": "New Tag",
                "workspace": self.workspace.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(
            Notification.objects.filter(
                user=self.owner,
                event_type="tag_created",
            ).exists()
        )