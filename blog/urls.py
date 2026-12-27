from django.urls import path

from . import views

urlpatterns = [
    path('', views.blog_list, name='blog_list'),
    path('post/<slug:slug>/', views.post_detail, name='post_detail'),
    path('api/posts/', views.post_api, name='post_api'),
]
