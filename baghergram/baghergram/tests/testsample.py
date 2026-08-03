from django.test import TestCase
from django.contrib.auth import get_user_model

from net.models import Tag, Discussion, Message, Membership

User = get_user_model()


class QTalkModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='bagher', password='password123')

        self.tag = Tag.objects.create(title='hail_bagher')

        self.discussion = Discussion.objects.create(
            topic='baghergram is the future',
            description='let\'s talk about this masterpiece '
        )
        self.discussion.tags.add(self.tag)

        self.membership = Membership.objects.create(user=self.user, discussion=self.discussion)

        self.message = Message.objects.create(
            author=self.user,
            discussion=self.discussion,
            content='I\'m in love with this app!'
        )

    def test_tag_str(self):
        self.assertEqual(str(self.tag), '#hail_bagher')

    def test_discussion_str(self):
        self.assertEqual(str(self.discussion), 'baghergram is the future')

    def test_message_str(self):
        self.assertEqual(str(self.message), f'Comment on "{self.discussion}"')

    def test_membership_str(self):
        self.assertIn(str(self.user), str(self.membership))
        self.assertIn(str(self.discussion), str(self.membership))