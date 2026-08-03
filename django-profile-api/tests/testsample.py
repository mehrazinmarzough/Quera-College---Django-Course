from django.test import TestCase
from django.urls import reverse

from rest_framework.test import APIClient

from accounts.models import Profile


class TestSampleTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.profile = Profile.objects.create(
            username='sample',
            email='sample@example.com',
            bio='',
            avatar_url='',
        )

    def test_get_profile(self):
        url = reverse('accounts:profile_detail', args=[self.profile.id])
        res = self.client.get(url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['username'], 'sample')
