from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from pets.models import Pet


def get_pet_by_uuid(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    return HttpResponse(f"This is {pet.name}, a lovely {pet.species}!")


def get_visit_by_slug(request, pet_slug):
    pet = get_object_or_404(Pet, slug=pet_slug)
    number = pet.visit_set.count()
    return HttpResponse(f"{pet.name} has been to the vet {number} times!")


def get_vaccine_status_by_slug(request, pet_slug):
    pet = get_object_or_404(Pet, slug=pet_slug)
    return HttpResponse(pet.vaccine_message)
