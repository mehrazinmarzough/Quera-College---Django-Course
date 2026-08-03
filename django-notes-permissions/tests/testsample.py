from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from notes.models import Note


User = get_user_model()


class SampleNotesPermissionTests(APITestCase):
    """تست نمونه (نسخه‌ی سبک‌تر)

    چند تست ساده برای اینکه کاربر سریع متوجه شود
    پیاده‌سازی‌اش در مسیر درست است.
    """

    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="pass1234")
        self.bob = User.objects.create_user(username="bob", password="pass1234")

        self.public_note = Note.objects.create(
            owner=self.alice,
            title="Public",
            body="hello",
            visibility=Note.VISIBILITY_PUBLIC,
            is_archived=False,
        )
        self.private_note = Note.objects.create(
            owner=self.alice,
            title="Private",
            body="secret",
            visibility=Note.VISIBILITY_PRIVATE,
            is_archived=False,
        )

    def test_anonymous_list_only_public(self):
        resp = self.client.get("/api/notes/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK, resp.data)
        ids = [row["id"] for row in resp.data]
        self.assertEqual(ids, [self.public_note.id])

    def test_authenticated_list_includes_own_private(self):
        self.client.force_authenticate(user=self.alice)
        resp = self.client.get("/api/notes/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK, resp.data)
        ids = sorted([row["id"] for row in resp.data])
        self.assertEqual(ids, sorted([self.public_note.id, self.private_note.id]))

    def test_owner_can_archive(self):
        self.client.force_authenticate(user=self.alice)
        resp = self.client.post(f"/api/notes/{self.private_note.id}/archive/", {}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK, resp.data)
        self.assertEqual(resp.data["is_archived"], True)
