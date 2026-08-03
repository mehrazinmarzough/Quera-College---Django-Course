from django.urls import path
from .views import (
    PostListView, PostDetailView,
    PostCreateView, PostUpdateView, PostDeleteView,  # TODO: replace with corresponding CBVs
)

app_name = 'blog'

urlpatterns = [
    path('', PostListView.as_view(), name='post_list'),
    path('post/<int:pk>/', PostDetailView.as_view(), name='post_detail'),

    path('post/create/', PostCreateView.as_view(), name='post_create'),  # TODO: replace with corresponding CBV
    path('post/<int:pk>/edit/', PostUpdateView.as_view(), name='post_update'),  # TODO: replace with corresponding CBV
    path('post/<int:pk>/delete/', PostDeleteView.as_view(), name='post_delete'),  # TODO: replace with corresponding CBV
]
