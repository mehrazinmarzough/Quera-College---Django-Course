from django.urls import path
from .views import (
    report_list_view,
    report_detail_view,
    report_create_view,
    report_update_view,
    report_delete_view,
)

app_name = 'reports'

urlpatterns = [
    path('', report_list_view, name='report-list'),
    path('report/<int:pk>/', report_detail_view, name='report-detail'),
    path('report/create/', report_create_view, name='report-create'),
    path('report/<int:pk>/edit/', report_update_view, name='report-update'),
    path('report/<int:pk>/delete/', report_delete_view, name='report-delete'),
]
