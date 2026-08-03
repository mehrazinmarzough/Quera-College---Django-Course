from django.shortcuts import render, HttpResponse
from django.views import View

from .models import Musician, Album


class Musician_list(View):
    def get(self,request):
        name_list = Musician.objects.values_list('name', flat=True).order_by('name')
        return HttpResponse(name_list)
