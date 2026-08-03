from django import forms


class PersonalInformation(forms.Form):
    GENDERS = (
        ('m', 'Male'),
        ('f', 'Female')
    )
    gender = forms.ChoiceField(choices=GENDERS)
    full_name = forms.CharField()  # 5 <= fullname's length <= 60
    height = forms.IntegerField()     # 70 <= height <= 250
    age = forms.IntegerField()        # 14 <= age <= 99

    def clean_full_name(self):
        name = self.cleaned_data['full_name']
        if len(name) < 5:
            raise forms.ValidationError("name < 5")
        if len(name) > 60:
            raise forms.ValidationError("name > 60")
        if not name.istitle():
            raise forms.ValidationError("name not title")

        return name

    def clean_height(self):
        height = self.cleaned_data['height']
        if height < 70:
            raise forms.ValidationError("height < 70")
        if height > 250:
            raise forms.ValidationError("height > 250")

        return height

    def clean_age(self):
        age = self.cleaned_data['age']
        if age < 14:
            raise forms.ValidationError("age < 14")
        if age > 99:
            raise forms.ValidationError("age > 99")
        return age
