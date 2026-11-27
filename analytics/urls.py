from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.analytics_home, name='home'),
    path('station/<str:station_id>/', views.station_detail, name='station_detail'),
    path('state/<str:state_name>/', views.state_analytics, name='state_analytics'),
    path('spark-jobs/', views.spark_jobs, name='spark_jobs'),
    path('compare/', views.comparative_analysis, name='comparative'),
]
