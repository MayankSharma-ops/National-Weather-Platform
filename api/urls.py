from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'api'

router = DefaultRouter()
router.register(r'stations', views.WeatherStationViewSet)
router.register(r'records', views.WeatherRecordViewSet)
router.register(r'daily', views.DailyAggregateViewSet)
router.register(r'monthly', views.MonthlyAggregateViewSet)
router.register(r'spark-jobs', views.SparkJobViewSet)
router.register(r'disasters', views.DisasterEventViewSet)
router.register(r'alerts', views.DisasterAlertViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('summary/', views.dashboard_summary, name='dashboard_summary'),
    path('state/<str:state_name>/', views.state_summary, name='state_summary'),
]
