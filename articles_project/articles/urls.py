from django.urls import path
from . import api, views

urlpatterns = [
    path('articles', views.article_list, name='article_list'),
    path('articles/create', views.article_create, name='article_create'),
    path('articles/<int:id>/edit', views.article_edit, name='article_edit'),
    path('api/articles', api.article_collection, name='api_collection'),
    path('api/articles/<int:id>', api.article_detail, name='api_detail'),
]
