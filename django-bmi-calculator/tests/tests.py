from django import forms
from django.test import TestCase

from bmi.forms import BMIForm


class BMIFormStructureTest(TestCase):

    def setUp(self):
        self.form = BMIForm()


    # Test Fields
    def test_fields_exist(self):
        # expected_fields = ['height', 'weight', 'age', 'gender']
        fields = list(self.form.fields.keys())
        self.assertIn('height', fields)
        self.assertIn('weight', fields)
        self.assertIn('age', fields)
        self.assertIn('gender', fields)
        self.assertEqual(len(self.form.fields.keys()), 4)

    def test_field_types(self):
        self.assertIsInstance(self.form.fields['height'], forms.FloatField)
        self.assertIsInstance(self.form.fields['weight'], forms.FloatField)
        self.assertIsInstance(self.form.fields['age'], forms.IntegerField)
        self.assertIsInstance(self.form.fields['gender'], forms.ChoiceField)

    def test_validators(self):
        self.assertEqual(self.form.fields['height'].min_value, 1) # type: ignore
        self.assertEqual(self.form.fields['weight'].min_value, 1) # type: ignore
        self.assertEqual(self.form.fields['age'].min_value, 20) # type: ignore
        self.assertEqual(self.form.fields['age'].max_value, 120) # type: ignore

    def test_widgets(self):
        self.assertIsInstance(self.form.fields['height'].widget, forms.TextInput)
        self.assertEqual(self.form.fields['height'].widget.attrs.get('class'), 'form-control')

        self.assertIsInstance(self.form.fields['weight'].widget, forms.TextInput)
        self.assertEqual(self.form.fields['weight'].widget.attrs.get('class'), 'form-control')

        self.assertIsInstance(self.form.fields['age'].widget, forms.NumberInput)
        self.assertEqual(self.form.fields['age'].widget.attrs.get('class'), 'form-control')

        self.assertIsInstance(self.form.fields['gender'].widget, forms.Select)
        self.assertEqual(self.form.fields['gender'].widget.attrs.get('class'), 'form-select')

    def test_gender_choices(self):
        choices = self.form.fields['gender'].choices
        self.assertIn(('M', 'Male'), choices)
        self.assertIn(('F', 'Female'), choices)
        self.assertEqual(len(choices), 2) # type: ignore


    # Test Validation
    def test_valid_form(self):
        data = {
            "height": 180,
            "weight": 75,
            "age": 25,
            "gender": "M"
        }
        form = BMIForm(data=data)
        self.assertTrue(form.is_valid())

        result = form.get_result()
        self.assertIn("bmi", result)
        self.assertIn("category", result)
        self.assertIn("body_fat", result)

    def test_missing_fields(self):
        data = {
            "height": 180,
            "weight": 75,
        }
        form = BMIForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('age', form.errors)
        self.assertIn('gender', form.errors)

    def test_invalid_values(self):
        data = {
            "height": -10,
            "weight": 0,
            "age": 150,
            "gender": "X"
        }
        form = BMIForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('height', form.errors)
        self.assertIn('weight', form.errors)
        self.assertIn('age', form.errors)
        self.assertIn('gender', form.errors)


    # Test self.get_result()
    def test_normal_bmi_male(self):
        data = {
            "height": 180, 
            "weight": 75, 
            "age": 25, 
            "gender": "M"
        }
        form = BMIForm(data=data)
        self.assertTrue(form.is_valid())
        result = form.get_result()
        self.assertAlmostEqual(result['bmi'], 23.15, places=2)
        self.assertEqual(result['category'], "Healthy weight")
        self.assertAlmostEqual(result['body_fat'], 17.3, places=1)

    def test_underweight_female(self):
        data = {
            "height": 165, 
            "weight": 45, 
            "age": 30, 
            "gender": "F"
        }
        form = BMIForm(data=data)
        self.assertTrue(form.is_valid())
        
        result = form.get_result()
        self.assertAlmostEqual(result['bmi'], 16.53, places=2)
        self.assertEqual(result['category'], "Underweight")
        self.assertAlmostEqual(result['body_fat'], 21.3, places=1)

    def test_overweight_male(self):
        data = {
            "height": 170, 
            "weight": 80, 
            "age": 40, 
            "gender": "M"
        }
        form = BMIForm(data=data)
        self.assertTrue(form.is_valid())

        result = form.get_result()
        self.assertAlmostEqual(result['bmi'], 27.68, places=2)
        self.assertEqual(result['category'], "Overweight")
        self.assertAlmostEqual(result['body_fat'], 26.2, places=1)

    def test_obese_female(self):
        data = {
            "height": 160, 
            "weight": 85, 
            "age": 50, 
            "gender": "F"
        }
        form = BMIForm(data=data)
        self.assertTrue(form.is_valid())
        
        result = form.get_result()
        self.assertAlmostEqual(result['bmi'], 33.20, places=2)
        self.assertEqual(result['category'], "Obese")
        self.assertAlmostEqual(result['body_fat'], 45.9, places=1)
