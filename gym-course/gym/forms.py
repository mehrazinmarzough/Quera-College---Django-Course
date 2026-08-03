from django import forms
from django.utils import timezone

from gym.models import Course, Enrollment


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = "__all__"
        widgets = {
            'name': forms.TextInput(attrs={'type': 'char', 'class': 'form-control'}),
            'coach': forms.TextInput(attrs={'type': 'char', 'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'type': 'number', 'class': 'form-control'}),
        }

    def clean_capacity(self):
        capacity = self.cleaned_data.get('capacity')
        if capacity < 5:
            raise forms.ValidationError(message='Capacity should be at least 5.')

        return capacity

    def clean_start_date(self):
        today = timezone.now().date()
        start_date = self.cleaned_data.get('start_date')
        if start_date < today:
            raise forms.ValidationError(message='Start date cannot be in the past.')

        return start_date

    def clean_end_date(self):
        return self.cleaned_data.get('end_date')

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_date')
        end = cleaned.get('end_date')
        if start is None or end is None:
            return cleaned
        if end <= start:
            raise forms.ValidationError('End date must be after start date.')
        return cleaned


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        exclude = ['registered_at', 'course']
        widgets = {
            'first_name': forms.TextInput(attrs={'type': 'char', 'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'type': 'char', 'class': 'form-control'}),
            'national_id': forms.TextInput(attrs={'type': 'char', 'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'type': 'email', 'class': 'form-control'}),
        }

    def __init__(self,  *args, **kwargs):
        self.course = kwargs.pop('course', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        course = getattr(self, 'course', None)

        enrolled_count = Enrollment.objects.filter(course=course).count()
        if enrolled_count >= course.capacity:
            raise forms.ValidationError('This course is already full.')

        return cleaned_data

