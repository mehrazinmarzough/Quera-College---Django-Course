from django import forms
from django.core.validators import MinValueValidator, MaxValueValidator


class BMIForm(forms.Form):
    # min_validator = MinValueValidator()
    # max_validator = MaxValueValidator(120)

    height = forms.FloatField(label='Height (cm)',
                              min_value=1,
                            #   validators=[min_validator],
                              widget=forms.TextInput(attrs={'placeholder': 'Enter height in centimeters',
                                                            'class': 'form-control'}, ))
    weight = forms.FloatField(label='Weight (kg)',
                              min_value=1,
                            #   validators=[min_validator],
                              widget=forms.TextInput(attrs={'placeholder': 'Enter height in centimeters',
                                                            'class': 'form-control'}))
    age = forms.IntegerField(label='Age',
                             min_value=20,
                             max_value=120,
                            #  validators=[min_validator, max_validator],
                             widget=forms.NumberInput(attrs={'placeholder': 'Enter weight in kilograms',
                                                           'class': 'form-control'}))

    gender = forms.ChoiceField(choices=(('M', 'Male'), ('F', 'Female')),
                               label='Gender',
                               widget=forms.Select(attrs={'class': 'form-select'}))

    def calculate_bmi(self, height_m, weight):
        return round(weight / (height_m ** 2), 2)

    def calculate_fat(self, bmi, age, gender):
        return round((1.20 * bmi) + (0.23 * age) - (10.8 * int(gender == 'M')) - 5.4, 1)

    def get_result(self) -> dict:
        height = self.cleaned_data['height']
        height_m = height / 100
        weight = self.cleaned_data['weight']
        age = self.cleaned_data['age']
        gender = self.cleaned_data['gender']

        bmi = self.calculate_bmi(height_m, weight)
        fat = self.calculate_fat(bmi, age, gender)

        if bmi < 18.5:
            category = 'Underweight'
        elif bmi < 25:
            category = 'Healthy weight'
        elif bmi < 30:
            category = 'Overweight'
        else:
            category = 'Obese'

        return {
            'bmi': bmi,
            'body_fat': fat,
            'category': category
        }
