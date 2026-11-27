from rest_framework import serializers
from analytics.models import WeatherStation, WeatherRecord, DailyAggregate, MonthlyAggregate, SparkJobLog
from disasters.models import DisasterEvent, DisasterAlert, DisasterImpactReport


class WeatherStationSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherStation
        fields = '__all__'


class WeatherRecordSerializer(serializers.ModelSerializer):
    station_name = serializers.CharField(source='station.name', read_only=True)

    class Meta:
        model = WeatherRecord
        fields = '__all__'


class DailyAggregateSerializer(serializers.ModelSerializer):
    station_name = serializers.CharField(source='station.name', read_only=True)
    station_id_code = serializers.CharField(source='station.station_id', read_only=True)

    class Meta:
        model = DailyAggregate
        fields = '__all__'


class MonthlyAggregateSerializer(serializers.ModelSerializer):
    station_name = serializers.CharField(source='station.name', read_only=True)

    class Meta:
        model = MonthlyAggregate
        fields = '__all__'


class SparkJobLogSerializer(serializers.ModelSerializer):
    duration_seconds = serializers.SerializerMethodField()

    class Meta:
        model = SparkJobLog
        fields = '__all__'

    def get_duration_seconds(self, obj):
        if obj.duration:
            return obj.duration.total_seconds()
        return None


class DisasterEventSerializer(serializers.ModelSerializer):
    disaster_type_display = serializers.CharField(source='get_disaster_type_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)

    class Meta:
        model = DisasterEvent
        fields = '__all__'


class DisasterAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = DisasterAlert
        fields = '__all__'


class DisasterImpactReportSerializer(serializers.ModelSerializer):
    event_title = serializers.CharField(source='event.title', read_only=True)

    class Meta:
        model = DisasterImpactReport
        fields = '__all__'
