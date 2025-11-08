from django.urls import path
from . import views

app_name = 'couriers'

urlpatterns = [
    path('', views.track, name='home'),
    path('me/', views.user_dashboard, name='user_dashboard'),
    path('create/', views.create_courier, name='courier_create'),
    path('update/<str:tracking_id>/', views.update_status, name='status_update'),
    path('detail/<str:tracking_id>/', views.courier_detail, name='courier_detail'),
    path('api/track/<str:tracking_id>/', views.api_track, name='api_track'),
]
