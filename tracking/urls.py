from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('track/<str:tracking_id>/', views.detail, name='tracking_detail'),
    path('api/track/<str:tracking_id>/', views.api_track, name='api_track'),
]
