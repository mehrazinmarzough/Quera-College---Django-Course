import datetime

from django import forms
from django.core.exceptions import ValidationError

from gym.models import GymMember


class SignUpForm(forms.Form):
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'})
    )

    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control',
                                      'placeholder': 'Enter your password'})
    )

    password_confirm = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control',
                                          'placeholder': 'Confirm your password'})
    )

    first_name = forms.CharField(
        max_length=50,
        label='First Name',
        widget=forms.TextInput(attrs={'class': 'form-control',
                                      'placeholder': 'Enter your first name'})
    )

    last_name = forms.CharField(
        max_length=50,
        label='Last Name',
        widget=forms.TextInput(attrs={'class': 'form-control',
                                      'placeholder': 'Enter your last name'})
    )

    birthdate = forms.DateField(
        label='Birthdate',
        widget=forms.DateInput(attrs={'class': 'form-control',
                                      'type': 'date'})
    )

    start_date = forms.DateField(
        required=False,
        label='Start Date',
        widget=forms.DateInput(attrs={'class': 'form-control',
                                      'type': 'date',
                                      }),
        help_text='When you started working out (leave blank to use today\'s date).'
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        emails = GymMember.objects.values_list('email')
        for e in emails:
            if e[0] == email:
                raise forms.ValidationError(message='This email is already registered. Please use a different email.')

        return email

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if len(password) < 8:
            raise forms.ValidationError(message='Password must be at least 8 characters long.')
        no_upper = True
        for c in password:
            if c.isupper():
                no_upper=False
                break
        if no_upper:
            raise forms.ValidationError(message='Password must contain at least one uppercase letter.')

        no_digit = True
        for c in password:
            if c.isdigit():
                no_digit = False
                break
        if no_digit:
            raise forms.ValidationError(message='Password must contain at least one number.')

        return password

    def clean_birthdate(self):
        birthdate = self.cleaned_data.get('birthdate')
        birth_year = birthdate.year
        this_year = datetime.date.today().year
        if this_year - birth_year < 18:
            raise forms.ValidationError(message='You must be at least 18 years old to register.')

        return birthdate

    def clean_start_date(self):
        start_date = self.cleaned_data.get('start_date')
        if not start_date:
            start_date = datetime.date.today()

        return start_date

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password != password_confirm:
            raise forms.ValidationError(message='Passwords do not match.')

        return cleaned_data
