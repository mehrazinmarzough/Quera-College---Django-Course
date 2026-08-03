from django.test import TestCase
from django.db import connection
from django.test.utils import CaptureQueriesContext

from net.queries import get_all_discussions


class BagherGramSampleTests(TestCase):
    fixtures = ('init.json', )

    def test_get_all_discussions_query_count(self):
        """
        باید فقط 1 کوئری برای discussions و 2 تا برای prefetch های tags و users زده بشه.
        """
        with CaptureQueriesContext(connection) as ctx:
            discussions = get_all_discussions()
            for d in discussions:
                list(d.tags.all())
                list(d.users.all())
        self.assertLessEqual(len(ctx.captured_queries), 4)