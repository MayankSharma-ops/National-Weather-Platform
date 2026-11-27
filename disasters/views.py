from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Avg, Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
import json

from .models import DisasterEvent, DisasterAlert, DisasterImpactReport
from analytics.models import WeatherStation, DailyAggregate


def disaster_dashboard(request):
    """Disaster management overview dashboard."""
    # Active alerts
    active_alerts = DisasterAlert.objects.filter(is_active=True).order_by('-severity')

    # Recent disasters
    recent_disasters = DisasterEvent.objects.order_by('-start_date')[:10]

    # Disaster statistics
    stats = DisasterEvent.objects.aggregate(
        total_events=Count('id'),
        total_affected=Sum('affected_population'),
        total_casualties=Sum('casualties'),
        total_loss=Sum('economic_loss_crores'),
    )

    # Disasters by type
    by_type = DisasterEvent.objects.values('disaster_type').annotate(
        count=Count('id'),
        total_affected=Sum('affected_population'),
    ).order_by('-count')

    # Disasters by state
    by_state = DisasterEvent.objects.values('state').annotate(
        count=Count('id'),
        total_casualties=Sum('casualties'),
    ).order_by('-count')[:15]

    # Monthly trend
    monthly_trend = DisasterEvent.objects.extra(
        select={'month': "strftime('%%Y-%%m', start_date)"}
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')

    context = {
        'active_alerts': active_alerts,
        'recent_disasters': recent_disasters,
        'stats': stats,
        'by_type': json.dumps(list(by_type), default=str),
        'by_state': json.dumps(list(by_state), default=str),
        'monthly_trend': json.dumps(list(monthly_trend), default=str),
    }
    return render(request, 'disasters/disaster_dashboard.html', context)


def disaster_detail(request, pk):
    """Detailed view of a specific disaster event."""
    event = get_object_or_404(DisasterEvent, pk=pk)

    # Get weather data around the disaster period
    weather_data = []
    if event.affected_stations.exists():
        start = event.start_date - timedelta(days=7)
        end = event.end_date or event.start_date + timedelta(days=7)
        weather_data = DailyAggregate.objects.filter(
            station__in=event.affected_stations.all(),
            date__gte=start.date(),
            date__lte=end.date(),
        ).values('date').annotate(
            avg_temp=Avg('avg_temperature'),
            total_rain=Sum('total_rainfall'),
            max_wind=Avg('max_wind_speed'),
        ).order_by('date')

    # Impact report
    try:
        impact = event.impact_report
    except DisasterImpactReport.DoesNotExist:
        impact = None

    context = {
        'event': event,
        'weather_data': json.dumps(list(weather_data), default=str),
        'impact': impact,
    }
    return render(request, 'disasters/disaster_detail.html', context)


def alert_list(request):
    """List all active and recent alerts."""
    active_alerts = DisasterAlert.objects.filter(is_active=True)
    past_alerts = DisasterAlert.objects.filter(is_active=False)[:20]

    context = {
        'active_alerts': active_alerts,
        'past_alerts': past_alerts,
    }
    return render(request, 'disasters/alert_list.html', context)


def disaster_map(request):
    """Interactive map showing disaster events and risk zones."""
    events = DisasterEvent.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False
    ).values(
        'id', 'title', 'disaster_type', 'severity',
        'latitude', 'longitude', 'state', 'start_date',
        'affected_population'
    )

    stations = WeatherStation.objects.values(
        'station_id', 'name', 'state', 'latitude', 'longitude'
    )

    context = {
        'events': json.dumps(list(events), default=str),
        'stations': json.dumps(list(stations), default=str),
    }
    return render(request, 'disasters/disaster_map.html', context)


def risk_analysis(request):
    """Risk analysis view correlating weather with disasters."""
    # High-risk states (most disasters)
    high_risk_states = DisasterEvent.objects.values('state').annotate(
        total_events=Count('id'),
        avg_severity=Avg('severity'),
        total_affected=Sum('affected_population'),
        total_loss=Sum('economic_loss_crores'),
    ).order_by('-total_events')[:10]

    # Disaster type analysis
    type_analysis = DisasterEvent.objects.values('disaster_type').annotate(
        total_events=Count('id'),
        avg_severity=Avg('severity'),
        total_casualties=Sum('casualties'),
        total_loss=Sum('economic_loss_crores'),
    ).order_by('-total_events')

    context = {
        'high_risk_states': json.dumps(list(high_risk_states), default=str),
        'type_analysis': json.dumps(list(type_analysis), default=str),
    }
    return render(request, 'disasters/risk_analysis.html', context)
