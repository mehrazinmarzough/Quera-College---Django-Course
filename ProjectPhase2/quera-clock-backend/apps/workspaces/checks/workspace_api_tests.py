from django.urls import reverse
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from apps.notifications.models import Notification
from apps.users.models import User
from apps.workspaces.models import Workspace, WorkspaceMembership


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class WorkspaceApiChecks(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            mobile="09111111111",
            password="test1",
        )

    def test_owner_can_create_workspace(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse("workspaces-list"),
            {
                "name": "My Workspace",
                "description": "Test workspace",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        workspace = Workspace.objects.get(id=response.data["id"])

        self.assertEqual(workspace.owner, self.user)

    def test_member_only_sees_joined_workspaces(self):
        member = User.objects.create_user(
            mobile="09222222222",
            password="test2",
        )

        joined_workspace = Workspace.objects.create(
            owner=self.user,
            name="Joined Workspace",
        )

        WorkspaceMembership.objects.create(
            workspace=joined_workspace,
            user=member,
            role="member",
        )

        other_workspace = Workspace.objects.create(
            owner=self.user,
            name="Other Workspace",
        )

        self.client.force_authenticate(user=member)

        response = self.client.get(
            reverse("workspaces-list")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        workspace_ids = [
            workspace["id"]
            for workspace in response.data["results"]
        ]

        self.assertIn(joined_workspace.id, workspace_ids)
        self.assertNotIn(other_workspace.id, workspace_ids)

    def test_owner_can_add_member(self):
        member = User.objects.create_user(
            mobile="09222222222",
            password="test2",
        )

        workspace = Workspace.objects.create(
            owner=self.user,
            name="My Workspace",
        )

        # Workspace creation already creates the owner's membership.

        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse("workspace-memberships-list"),
            {
                "workspace": workspace.id,
                "user": member.id,
                "role": "member",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(
            WorkspaceMembership.objects.filter(
                workspace=workspace,
                user=member,
                is_deleted=False,
            ).exists()
        )

    def test_member_cannot_add_member(self):
        member = User.objects.create_user(
            mobile="09222222222",
            password="test2",
        )

        new_member = User.objects.create_user(
            mobile="09333333333",
            password="test3",
        )

        workspace = Workspace.objects.create(
            owner=self.user,
            name="My Workspace",
        )

        # Workspace creation already creates the owner's membership.

        WorkspaceMembership.objects.create(
            workspace=workspace,
            user=member,
            role="member",
        )

        self.client.force_authenticate(user=member)

        response = self.client.post(
            reverse("workspace-memberships-list"),
            {
                "workspace": workspace.id,
                "user": new_member.id,
                "role": "member",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.assertFalse(
            WorkspaceMembership.objects.filter(
                workspace=workspace,
                user=new_member,
                is_deleted=False,
            ).exists()
        )

    def test_adding_member_creates_notification(self):
        member = User.objects.create_user(
            mobile="09222222222",
            password="test2",
        )

        workspace = Workspace.objects.create(
            owner=self.user,
            name="My Workspace",
        )

        # Workspace creation already creates the owner's membership.

        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse("workspace-memberships-list"),
            {
                "workspace": workspace.id,
                "user": member.id,
                "role": "member",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(
            Notification.objects.filter(
                user=member,
                event_type="workspace_membership_added",
            ).exists()
        )