from django.urls import path, include

urlpatterns = [
    path('api/', include('radio.urls', namespace='radio')),
]
