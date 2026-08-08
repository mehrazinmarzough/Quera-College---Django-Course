from django import forms
from django.core.exceptions import ValidationError


class UploadFileForm(forms.Form):
    file_name = forms.CharField(min_length=3, max_length=30)
    file = forms.FileField()

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            if file.size > 1024*1024*5:
                raise ValidationError("حجم فایل نباید بیشتر از ۵ مگابایت باشد.")
            if not file.name.endswith((".pdf", ".png", ".jpg")):
                raise ValidationError("فرمت فایل پشتیبانی نمی‌شود.")

        return file
