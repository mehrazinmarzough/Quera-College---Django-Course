from django.test import TestCase

from blog.models import Author, Profile, Category, Article

class SampleTest(TestCase):
    def setUp(self):
        self.author = Author.objects.create(username="amir_dev", email="amir@example.com")
        self.profile = Profile.objects.create(author=self.author, first_name="Amir", last_name="Dehghan", bio="Django Developer")

        self.cat1 = Category.objects.create(name="Django")
        self.cat2 = Category.objects.create(name="Web Development")

        self.article1 = Article.objects.create(title="Django ORM", content="Intro to ORM", author=self.author)
        self.article1.category.add(self.cat1, self.cat2)

        self.article2 = Article.objects.create(title="CBVs in Django", content="Class-based views explained", author=self.author)
        self.article2.category.add(self.cat1)

    def test_author_profile_relationship(self):
        self.assertEqual(self.author.profile, self.profile)
        self.assertEqual(f"{self.profile.first_name} {self.profile.last_name}", str(self.profile))

    def test_author_articles_relationship(self):
        self.assertEqual(self.author.articles.count(), 2)
        titles = self.author.articles.values_list('title', flat=True)
        self.assertIn("Django ORM", titles)
        self.assertIn("CBVs in Django", titles)

    def test_article_category_relationship(self):
        self.assertEqual(self.article1.category.count(), 2)
        self.assertIn(self.cat1, self.article1.category.all())
        self.assertIn(self.cat2, self.article1.category.all())

        self.assertEqual(self.article2.category.count(), 1)
        self.assertIn(self.cat1, self.article2.category.all())

    def test_category_articles_reverse_relationship(self):
        self.assertEqual(self.cat1.articles.count(), 2)
        self.assertEqual(self.cat2.articles.count(), 1)
        self.assertIn(self.article1, self.cat2.articles.all())
