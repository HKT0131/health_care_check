from django.urls import path
from . import views

app_name = 'records'

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload, name='upload'),
    path('record/<uuid:pk>/', views.detail, name='detail'),
    path('record/<uuid:pk>/edit/', views.edit, name='edit'),
    path('api/record/<uuid:pk>/', views.api_record, name='api_record'),
]
