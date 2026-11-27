from django.db import models
from analytics.models import WeatherStation


class DisasterEvent(models.Model):
    """Recorded disaster event linked to weather conditions."""
    DISASTER_TYPES = [
        ('flood', 'Flood'),
        ('cyclone', 'Cyclone'),
        ('drought', 'Drought'),
        ('heatwave', 'Heat Wave'),
        ('coldwave', 'Cold Wave'),
        ('thunderstorm', 'Thunderstorm'),
        ('tornado', 'Tornado'),
        ('landslide', 'Landslide'),
        ('tsunami', 'Tsunami'),
        ('cloudburst', 'Cloudburst'),
    ]

    SEVERITY_CHOICES = [
        (1, 'Low'),
        (2, 'Moderate'),
        (3, 'High'),
        (4, 'Severe'),
        (5, 'Catastrophic'),
    ]

    title = models.CharField(max_length=300)
    disaster_type = models.CharField(max_length=20, choices=DISASTER_TYPES, db_index=True)
    severity = models.IntegerField(choices=SEVERITY_CHOICES, default=1)
    description = models.TextField(blank=True)
    state = models.CharField(max_length=100, db_index=True)
    district = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    start_date = models.DateTimeField(db_index=True)
    end_date = models.DateTimeField(null=True, blank=True)
    affected_population = models.BigIntegerField(default=0)
    casualties = models.IntegerField(default=0)
    economic_loss_crores = models.FloatField(default=0, help_text="Economic loss in crores INR")
    affected_stations = models.ManyToManyField(WeatherStation, blank=True, related_name='disaster_events')
    source = models.CharField(max_length=200, blank=True, help_text="Data source (NDMA, IMD, etc.)")
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['disaster_type', 'start_date']),
            models.Index(fields=['state', 'start_date']),
        ]

    def __str__(self):
        return f"{self.get_disaster_type_display()} - {self.title} ({self.start_date.strftime('%Y-%m-%d')})"

    @property
    def duration_days(self):
        if self.end_date:
            return (self.end_date - self.start_date).days
        return None


class DisasterAlert(models.Model):
    """Active disaster alerts and warnings."""
    ALERT_LEVELS = [
        ('green', 'Green - No Warning'),
        ('yellow', 'Yellow - Watch'),
        ('orange', 'Orange - Alert'),
        ('red', 'Red - Warning'),
    ]

    title = models.CharField(max_length=300)
    alert_level = models.CharField(max_length=10, choices=ALERT_LEVELS)
    disaster_type = models.CharField(max_length=20, choices=DisasterEvent.DISASTER_TYPES)
    severity = models.IntegerField(choices=DisasterEvent.SEVERITY_CHOICES, default=2)
    description = models.TextField()
    state = models.CharField(max_length=100)
    districts = models.TextField(blank=True, help_text="Comma-separated list of affected districts")
    issued_at = models.DateTimeField(auto_now_add=True)
    valid_until = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    issued_by = models.CharField(max_length=100, default='System')
    related_event = models.ForeignKey(DisasterEvent, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-issued_at']

    def __str__(self):
        return f"[{self.alert_level.upper()}] {self.title}"


class DisasterImpactReport(models.Model):
    """Detailed impact report for a disaster event."""
    event = models.OneToOneField(DisasterEvent, on_delete=models.CASCADE, related_name='impact_report')
    houses_damaged = models.IntegerField(default=0)
    houses_destroyed = models.IntegerField(default=0)
    crops_affected_hectares = models.FloatField(default=0)
    roads_damaged_km = models.FloatField(default=0)
    bridges_damaged = models.IntegerField(default=0)
    schools_affected = models.IntegerField(default=0)
    hospitals_affected = models.IntegerField(default=0)
    power_outage_hours = models.FloatField(default=0)
    water_supply_disrupted = models.BooleanField(default=False)
    rescue_operations = models.IntegerField(default=0)
    relief_camps = models.IntegerField(default=0)
    people_evacuated = models.BigIntegerField(default=0)
    relief_distributed_crores = models.FloatField(default=0)
    report_date = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Impact Report: {self.event.title}"
