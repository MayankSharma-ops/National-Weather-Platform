from rest_framework import viewsets, filters, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from django.db.models import Avg, Sum, Count, Max, Min
from django.utils import timezone
from datetime import timedelta

from analytics.models import WeatherStation, WeatherRecord, DailyAggregate, MonthlyAggregate, SparkJobLog
from disasters.models import DisasterEvent, DisasterAlert, DisasterImpactReport
from .serializers import (
    WeatherStationSerializer, WeatherRecordSerializer,
    DailyAggregateSerializer, MonthlyAggregateSerializer,
    SparkJobLogSerializer, DisasterEventSerializer,
    DisasterAlertSerializer, DisasterImpactReportSerializer,
)


class WeatherStationViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for weather stations."""
    queryset = WeatherStation.objects.all()
    serializer_class = WeatherStationSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['station_id', 'name', 'state', 'city']
    ordering_fields = ['name', 'state']

    @action(detail=False, methods=['get'])
    def by_state(self, request):
        """Get stations grouped by state."""
        state = request.query_params.get('state', None)
        if state:
            stations = self.queryset.filter(state__icontains=state)
        else:
            stations = self.queryset
        serializer = self.get_serializer(stations, many=True)
        return Response(serializer.data)


class WeatherRecordViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for weather records."""
    queryset = WeatherRecord.objects.select_related('station').all()
    serializer_class = WeatherRecordSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['timestamp', 'temperature', 'rainfall']

    def get_queryset(self):
        queryset = super().get_queryset()
        station_id = self.request.query_params.get('station_id', None)
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)

        if station_id:
            queryset = queryset.filter(station__station_id=station_id)
        if start_date:
            queryset = queryset.filter(timestamp__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__date__lte=end_date)
        return queryset


class DailyAggregateViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for daily aggregated data."""
    queryset = DailyAggregate.objects.select_related('station').all()
    serializer_class = DailyAggregateSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        station_id = self.request.query_params.get('station_id', None)
        state = self.request.query_params.get('state', None)
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)

        if station_id:
            queryset = queryset.filter(station__station_id=station_id)
        if state:
            queryset = queryset.filter(station__state__icontains=state)
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        return queryset


class MonthlyAggregateViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for monthly aggregated data."""
    queryset = MonthlyAggregate.objects.select_related('station').all()
    serializer_class = MonthlyAggregateSerializer


class SparkJobViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for Spark job logs."""
    queryset = SparkJobLog.objects.all()
    serializer_class = SparkJobLogSerializer


class DisasterEventViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for disaster events."""
    queryset = DisasterEvent.objects.all()
    serializer_class = DisasterEventSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'state', 'district', 'description']
    ordering_fields = ['start_date', 'severity', 'affected_population']

    def get_queryset(self):
        queryset = super().get_queryset()
        disaster_type = self.request.query_params.get('type', None)
        state = self.request.query_params.get('state', None)
        severity = self.request.query_params.get('severity', None)

        if disaster_type:
            queryset = queryset.filter(disaster_type=disaster_type)
        if state:
            queryset = queryset.filter(state__icontains=state)
        if severity:
            queryset = queryset.filter(severity__gte=severity)
        return queryset


class DisasterAlertViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for disaster alerts."""
    queryset = DisasterAlert.objects.all()
    serializer_class = DisasterAlertSerializer

    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get only active alerts."""
        alerts = self.queryset.filter(is_active=True)
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)


@api_view(['GET'])
def dashboard_summary(request):
    """API endpoint for dashboard summary statistics."""
    now = timezone.now()
    last_30 = now - timedelta(days=30)

    summary = {
        'stations': {
            'total': WeatherStation.objects.count(),
            'active': WeatherStation.objects.filter(is_active=True).count(),
        },
        'records': {
            'total': WeatherRecord.objects.count(),
            'last_30_days': WeatherRecord.objects.filter(timestamp__gte=last_30).count(),
        },
        'weather_summary': DailyAggregate.objects.filter(
            date__gte=last_30.date()
        ).aggregate(
            avg_temp=Avg('avg_temperature'),
            max_temp=Max('max_temperature'),
            min_temp=Min('min_temperature'),
            total_rain=Sum('total_rainfall'),
        ),
        'disasters': {
            'total': DisasterEvent.objects.count(),
            'active_alerts': DisasterAlert.objects.filter(is_active=True).count(),
            'recent': DisasterEvent.objects.filter(start_date__gte=last_30).count(),
        },
        'spark_jobs': {
            'total': SparkJobLog.objects.count(),
            'completed': SparkJobLog.objects.filter(status='completed').count(),
            'failed': SparkJobLog.objects.filter(status='failed').count(),
        }
    }
    return Response(summary)


@api_view(['GET'])
def state_summary(request, state_name):
    """API endpoint for state-level weather summary."""
    stations = WeatherStation.objects.filter(state__icontains=state_name)

    weather = DailyAggregate.objects.filter(
        station__state__icontains=state_name
    ).aggregate(
        avg_temp=Avg('avg_temperature'),
        max_temp=Max('max_temperature'),
        min_temp=Min('min_temperature'),
        total_rain=Sum('total_rainfall'),
    )

    disasters = DisasterEvent.objects.filter(
        state__icontains=state_name
    ).aggregate(
        total=Count('id'),
        total_affected=Sum('affected_population'),
        total_loss=Sum('economic_loss_crores'),
    )

    return Response({
        'state': state_name,
        'stations_count': stations.count(),
        'weather': weather,
        'disasters': disasters,
    })
