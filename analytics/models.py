from django.db import models
from django.utils import timezone


class WeatherStation(models.Model):
    """Represents a weather monitoring station."""
    station_id = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=200)
    state = models.CharField(max_length=100)
    city = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    elevation = models.FloatField(help_text="Elevation in meters", null=True, blank=True)
    is_active = models.BooleanField(default=True)
    installed_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['state', 'name']

    def __str__(self):
        return f"{self.name} ({self.station_id}) - {self.state}"


class WeatherRecord(models.Model):
    """Individual weather observation record from a station."""
    station = models.ForeignKey(WeatherStation, on_delete=models.CASCADE, related_name='records')
    timestamp = models.DateTimeField(db_index=True)
    temperature = models.FloatField(help_text="Temperature in °C", null=True, blank=True)
    humidity = models.FloatField(help_text="Relative humidity %", null=True, blank=True)
    pressure = models.FloatField(help_text="Atmospheric pressure in hPa", null=True, blank=True)
    wind_speed = models.FloatField(help_text="Wind speed in km/h", null=True, blank=True)
    wind_direction = models.FloatField(help_text="Wind direction in degrees", null=True, blank=True)
    rainfall = models.FloatField(help_text="Rainfall in mm", default=0)
    visibility = models.FloatField(help_text="Visibility in km", null=True, blank=True)
    cloud_cover = models.IntegerField(help_text="Cloud cover percentage", null=True, blank=True)
    dew_point = models.FloatField(help_text="Dew point in °C", null=True, blank=True)
    uv_index = models.FloatField(null=True, blank=True)
    weather_condition = models.CharField(max_length=50, blank=True,
                                          choices=[
                                              ('clear', 'Clear'),
                                              ('cloudy', 'Cloudy'),
                                              ('rainy', 'Rainy'),
                                              ('stormy', 'Stormy'),
                                              ('foggy', 'Foggy'),
                                              ('snowy', 'Snowy'),
                                              ('hazy', 'Hazy'),
                                              ('thunderstorm', 'Thunderstorm'),
                                          ])

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['station', 'timestamp']),
            models.Index(fields=['timestamp', 'temperature']),
        ]

    def __str__(self):
        return f"{self.station.station_id} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"


class DailyAggregate(models.Model):
    """Daily aggregated weather statistics per station (Spark output)."""
    station = models.ForeignKey(WeatherStation, on_delete=models.CASCADE, related_name='daily_aggregates')
    date = models.DateField(db_index=True)
    avg_temperature = models.FloatField(null=True)
    min_temperature = models.FloatField(null=True)
    max_temperature = models.FloatField(null=True)
    avg_humidity = models.FloatField(null=True)
    total_rainfall = models.FloatField(default=0)
    avg_wind_speed = models.FloatField(null=True)
    max_wind_speed = models.FloatField(null=True)
    avg_pressure = models.FloatField(null=True)
    dominant_condition = models.CharField(max_length=50, blank=True)
    data_quality_score = models.FloatField(default=1.0, help_text="0-1 score indicating data completeness")

    class Meta:
        unique_together = ['station', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.station.station_id} - {self.date}"


class MonthlyAggregate(models.Model):
    """Monthly aggregated weather statistics per station (Spark output)."""
    station = models.ForeignKey(WeatherStation, on_delete=models.CASCADE, related_name='monthly_aggregates')
    year = models.IntegerField()
    month = models.IntegerField()
    avg_temperature = models.FloatField(null=True)
    min_temperature = models.FloatField(null=True)
    max_temperature = models.FloatField(null=True)
    avg_humidity = models.FloatField(null=True)
    total_rainfall = models.FloatField(default=0)
    avg_wind_speed = models.FloatField(null=True)
    max_wind_speed = models.FloatField(null=True)
    rainy_days = models.IntegerField(default=0)
    clear_days = models.IntegerField(default=0)
    storm_days = models.IntegerField(default=0)

    class Meta:
        unique_together = ['station', 'year', 'month']
        ordering = ['-year', '-month']

    def __str__(self):
        return f"{self.station.station_id} - {self.year}/{self.month:02d}"


class SparkJobLog(models.Model):
    """Logs for Spark pipeline job executions."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    job_name = models.CharField(max_length=200)
    job_type = models.CharField(max_length=50, choices=[
        ('ingest', 'Data Ingestion'),
        ('aggregate_daily', 'Daily Aggregation'),
        ('aggregate_monthly', 'Monthly Aggregation'),
        ('anomaly_detection', 'Anomaly Detection'),
        ('disaster_correlation', 'Disaster Correlation'),
    ])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    records_processed = models.BigIntegerField(default=0)
    records_output = models.BigIntegerField(default=0)
    error_message = models.TextField(blank=True)
    parameters = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.job_name} - {self.status} ({self.started_at.strftime('%Y-%m-%d %H:%M')})"

    @property
    def duration(self):
        if self.completed_at and self.started_at:
            return self.completed_at - self.started_at
        return None
