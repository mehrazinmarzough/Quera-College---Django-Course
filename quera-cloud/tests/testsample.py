import os
import string
from tempfile import NamedTemporaryFile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from upload_center.forms import UploadFileForm


def with_temp_file(suffix='.pdf', size=10):
    def decorator(func):
        def runner(*args, **kwargs):
            with NamedTemporaryFile(suffix=suffix) as f:
                if size > 0:
                    chunk = (string.printable[:10] * 10).encode('utf-8')
                    f.write(chunk * (size // len(chunk) + 1))
                f.truncate(size)
                f.seek(0)
                temp_file = SimpleUploadedFile(os.path.basename(f.name), f.read())
                func(*args, temp_file=temp_file, **kwargs)

        return runner

    return decorator


class TestAsyncUploaderSample(TestCase):

    @with_temp_file(suffix='.jpg')
    def test_valid_form(self, temp_file):
        form = UploadFileForm(data={'file_name': 'یک فایل'}, files={'file': temp_file})
        self.assertTrue(form.is_valid(), msg='\nفرم شما، مقادیر صحیح را نامعتبر شناسایی می‌کند.')

    @with_temp_file(suffix='.png')
    def test_form_invalid_name(self, temp_file):
        form = UploadFileForm(data={'file_name': 'یک'}, files={'file': temp_file})
        self.assertFalse(form.is_valid(), msg='\nفرم شما، نام فایل با طول کمتر از ۳ را معتبر شناسایی می‌کند.')
