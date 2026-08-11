from django.test import TestCase
from emails.tasks import send_welcome_email

class SampleTests(TestCase):
    def test_task_is_shared_task(self):
        self.assertTrue(hasattr(send_welcome_email, 'delay'), "تسک باید دکوریتور @shared_task داشته باشد.")
