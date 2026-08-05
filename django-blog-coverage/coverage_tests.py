from django.test import TestCase

from blog.models import BlogPost


class BlogCoverageTests(TestCase):
    def test_model(self):
        post = BlogPost.objects.create()
