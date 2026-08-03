from django.urls import path

from net import views

urlpatterns = [
    path('discussions/', views.discussions_list, name='discussions_list'),
    path('discussions/full/', views.discussions_full, name='discussions_full'),
    path('discussions/<int:discussion_id>/', views.discussion_detail, name='discussion_detail'),
    path('memberships/', views.bagher_memberships, name='bagher_memberships'),
]
