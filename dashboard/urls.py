from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home, name='home'),
    path('live/', views.live_weather, name='live_weather'),
    path('national/', views.national_overview, name='national_overview'),
]
