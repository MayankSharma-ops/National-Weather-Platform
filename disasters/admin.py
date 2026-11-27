from django.contrib import admin
from .models import DisasterEvent, DisasterAlert, DisasterImpactReport


@admin.register(DisasterEvent)
class DisasterEventAdmin(admin.ModelAdmin):
    list_display = ['title', 'disaster_type', 'severity', 'state', 'start_date', 'affected_population', 'is_verified']
    list_filter = ['disaster_type', 'severity', 'state', 'is_verified']
    search_fields = ['title', 'description', 'state', 'district']
    date_hierarchy = 'start_date'
    filter_horizontal = ['affected_stations']


@admin.register(DisasterAlert)
class DisasterAlertAdmin(admin.ModelAdmin):
    list_display = ['title', 'alert_level', 'disaster_type', 'state', 'issued_at', 'is_active']
    list_filter = ['alert_level', 'disaster_type', 'is_active', 'state']


@admin.register(DisasterImpactReport)
class DisasterImpactReportAdmin(admin.ModelAdmin):
    list_display = ['event', 'houses_damaged', 'casualties_count', 'people_evacuated']

    def casualties_count(self, obj):
        return obj.event.casualties
    casualties_count.short_description = 'Casualties'
