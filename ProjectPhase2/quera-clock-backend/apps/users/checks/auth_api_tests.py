from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.users.models import User



class RegisterTest(TestCase):
    def test_successful_register(self):
        ...


class LoginTest(TestCase):
    ...


class RefreshTest(TestCase):
    ...


class LogoutTest(TestCase):
    ...


class MeTest(TestCase):
    ...


class ProfilePictureAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            mobile="09123456789",
            password="testpassword123",
        )
        self.client.force_authenticate(user=self.user)
        self.url = reverse("profile-picture")

    def test_upload_profile_picture(self):
        image = SimpleUploadedFile(
            name="profile.jpg",
            content=b"fake image content",
            content_type="image/jpeg",
        )

        response = self.client.post(
            self.url,
            {"profile_picture": image},
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()

        self.assertTrue(self.user.profile_picture)
        self.assertEqual(
            self.user.profile_picture.name.split("/")[-1],
            "profile.jpg",
        )

    def test_upload_profile_picture_without_file(self):
        response = self.client.post(
            self.url,
            {},
            format="multipart",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            response.data,
            {"profile_picture": "This file is required."},
        )

    def test_delete_profile_picture(self):
        image = SimpleUploadedFile(
            name="profile.jpg",
            content=b"fake image content",
            content_type="image/jpeg",
        )

        self.user.profile_picture = image
        self.user.save()

        self.client.delete(self.url)

        self.assertEqual(
            self.client.delete(self.url).status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertFalse(self.user.profile_picture)

    def test_delete_profile_picture_when_no_picture_exists(self):
        response = self.client.delete(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertFalse(self.user.profile_picture)


class PasswordChangeAPITestCase(APITestCase):
    def setUp(self):
        self.old_password = "oldpassword123"
        self.new_password = "newpassword456"

        self.user = User.objects.create_user(
            mobile="09123456789",
            password=self.old_password,
        )

        self.client.force_authenticate(user=self.user)
        self.url = reverse("password-change")

    def test_password_change(self):
        response = self.client.patch(
            self.url,
            {
                "old_password": self.old_password,
                "new_password": self.new_password,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data,
            {"detail": "Password changed."},
        )

        self.user.refresh_from_db()

        self.assertTrue(
            self.user.check_password(self.new_password)
        )

        self.assertFalse(
            self.user.check_password(self.old_password)
        )


class UserSearchTest(TestCase):
    ...