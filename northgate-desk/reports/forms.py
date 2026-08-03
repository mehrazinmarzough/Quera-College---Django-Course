from django import forms
from .models import Report

class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['title', 'category', 'body', 'priority', 'is_public']
        labels = {
            'title': 'عنوان گزارش',
            'category': 'بخش',
            'body': 'شرح کامل',
            'priority': 'اولویت (اختیاری)',
            'is_public': 'گزارش عمومی باشد؟',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'field-input', 'placeholder': 'مثلاً: قطع برق طبقه سوم'}),
            'category': forms.TextInput(attrs={'class': 'field-input', 'placeholder': 'facilities / network / safety'}),
            'body': forms.Textarea(attrs={'rows': 8, 'class': 'field-textarea', 'placeholder': 'جزئیات گزارش را بنویسید...'}),
            'priority': forms.NumberInput(attrs={'class': 'field-input', 'placeholder': 'مثلاً 2'}),
            'is_public': forms.CheckboxInput(attrs={'class': 'field-check'}),
        }
