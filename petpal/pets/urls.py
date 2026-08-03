from django.urls import path

from pets.views import get_pet_by_uuid, get_visit_by_slug, get_vaccine_status_by_slug

# import views here

urlpatterns = [
    path('<uuid:pet_id>/',get_pet_by_uuid),
    path('<slug:pet_slug>/visits/', get_visit_by_slug),
    path('<slug:pet_slug>/vaccine-status/', get_vaccine_status_by_slug),

]