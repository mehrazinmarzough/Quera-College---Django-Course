from django.urls import path

from .views import profile_detail

app_name = 'accounts'

urlpatterns = [
    path('profiles/<int:id>/', profile_detail, name='profile_detail'),
]
