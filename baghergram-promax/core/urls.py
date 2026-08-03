import debug_toolbar

from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('__debug__/', include(debug_toolbar.urls)),
    path("net/", include("net.urls")),
    path("", TemplateView.as_view(template_name='home.html'), name='home'),
]
