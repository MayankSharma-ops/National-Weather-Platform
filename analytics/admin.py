from django.contrib import admin
from .models import WeatherStation, WeatherRecord, DailyAggregate, MonthlyAggregate, SparkJobLog


@admin.register(WeatherStation)
class WeatherStationAdmin(admin.ModelAdmin):
    list_display = ['station_id', 'name', 'state', 'city', 'latitude', 'longitude', 'is_active']
    list_filter = ['state', 'is_active']
    search_fields = ['station_id', 'name', 'state', 'city']


@admin.register(WeatherRecord)
class WeatherRecordAdmin(admin.ModelAdmin):
    list_display = ['station', 'timestamp', 'temperature', 'humidity', 'rainfall', 'weather_condition']
    list_filter = ['weather_condition', 'station__state']
    date_hierarchy = 'timestamp'
    raw_id_fields = ['station']


@admin.register(DailyAggregate)
class DailyAggregateAdmin(admin.ModelAdmin):
    list_display = ['station', 'date', 'avg_temperature', 'total_rainfall', 'avg_wind_speed']
    list_filter = ['station__state']
    date_hierarchy = 'date'


@admin.register(MonthlyAggregate)
class MonthlyAggregateAdmin(admin.ModelAdmin):
    list_display = ['station', 'year', 'month', 'avg_temperature', 'total_rainfall', 'rainy_days']
    list_filter = ['year', 'station__state']


@admin.register(SparkJobLog)
class SparkJobLogAdmin(admin.ModelAdmin):
    list_display = ['job_name', 'job_type', 'status', 'started_at', 'records_processed']
    list_filter = ['status', 'job_type']
