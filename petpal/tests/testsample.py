from datetime import date

from django.test import TestCase, Client

from pets.models import Pet, Visit


class PetsViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.pet = Pet.objects.create(
            name='Milo',
            species='cat',
            is_vaccinated=True
        )
        Visit.objects.create(pet=self.pet, date=date(2024, 1, 1), description='Checkup')
        Visit.objects.create(pet=self.pet, date=date(2024, 2, 2), description='Vaccination')

    def test_sample(self):
        response = self.client.get(f'/pets/{self.pet.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode().strip(), f'This is Milo, a lovely cat!')

        response = self.client.get(f'/pets/{self.pet.slug}/visits/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode().strip(), f'Milo has been to the vet 2 times!')

        response = self.client.get(f'/pets/{self.pet.slug}/vaccine-status/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode().strip(), f'Great! Milo is vaccinated.')
