from django.urls import path
from . import views

app_name = 'disasters'

urlpatterns = [
    path('', views.disaster_dashboard, name='dashboard'),
    path('event/<int:pk>/', views.disaster_detail, name='detail'),
    path('alerts/', views.alert_list, name='alerts'),
    path('map/', views.disaster_map, name='map'),
    path('risk/', views.risk_analysis, name='risk_analysis'),
]
