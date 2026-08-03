from django.contrib.auth.models import Group, Permission, User
from django.test import Client, TestCase
from django.urls import reverse

from reports.models import Report

class ReportAuthSampleTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.owner = User.objects.create_user(username='owner', password='pass12345')
        self.editor = User.objects.create_user(username='editor', password='pass12345')
        self.editor.user_permissions.add(Permission.objects.get(codename='edit_any_report'))
        self.reviewer = User.objects.create_user(username='reviewer', password='pass12345')
        self.reviewer.user_permissions.add(Permission.objects.get(codename='view_private_report'))
        self.supervisor = User.objects.create_user(username='supervisor', password='pass12345')
        supervisors = Group.objects.create(name='Supervisors')
        self.supervisor.groups.add(supervisors)

        self.public = Report.objects.create(title='public', reporter='owner', category='ops', body='public body', is_public=True)
        self.private = Report.objects.create(title='private', reporter='owner', category='ops', body='private body', is_public=False)

    def test_public_detail_is_visible_to_anonymous(self):
        res = self.client.get(reverse('reports:report-detail', args=[self.public.pk]))
        self.assertEqual(res.status_code, 200)

    def test_private_detail_forbidden_for_anonymous(self):
        res = self.client.get(reverse('reports:report-detail', args=[self.private.pk]))
        self.assertEqual(res.status_code, 403)

    def test_private_detail_allowed_for_reviewer_permission(self):
        self.client.force_login(self.reviewer)
        res = self.client.get(reverse('reports:report-detail', args=[self.private.pk]))
        self.assertEqual(res.status_code, 200)
