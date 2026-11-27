from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Avg, Sum, Max, Min, Count, Q
from django.utils import timezone
from datetime import timedelta
import json

from analytics.models import WeatherStation, WeatherRecord, DailyAggregate, MonthlyAggregate
from disasters.models import DisasterEvent, DisasterAlert


def home(request):
    """Main dashboard landing page with key metrics and overview."""
    now = timezone.now()
    last_30_days = now - timedelta(days=30)

    # Key metrics
    total_stations = WeatherStation.objects.count()
    active_stations = WeatherStation.objects.filter(is_active=True).count()
    total_records = WeatherRecord.objects.count()

    # Recent weather summary
    recent_daily = DailyAggregate.objects.filter(
        date__gte=last_30_days.date()
    ).aggregate(
        avg_temp=Avg('avg_temperature'),
        max_temp=Max('max_temperature'),
        min_temp=Min('min_temperature'),
        total_rain=Sum('total_rainfall'),
    )

    # Active disaster alerts
    active_alerts = DisasterAlert.objects.filter(
        is_active=True
    ).order_by('-severity')[:5]

    # Recent disasters
    recent_disasters = DisasterEvent.objects.order_by('-start_date')[:5]

    # State-wise station count for map
    state_data = WeatherStation.objects.values('state').annotate(
        count=Count('id'),
        avg_lat=Avg('latitude'),
        avg_lon=Avg('longitude'),
    ).order_by('state')

    # Temperature trend (last 30 days nationally)
    temp_trend = DailyAggregate.objects.filter(
        date__gte=last_30_days.date()
    ).values('date').annotate(
        avg_temp=Avg('avg_temperature'),
        total_rain=Sum('total_rainfall'),
    ).order_by('date')

    context = {
        'total_stations': total_stations,
        'active_stations': active_stations,
        'total_records': total_records,
        'recent_daily': recent_daily,
        'active_alerts': active_alerts,
        'recent_disasters': recent_disasters,
        'state_data': json.dumps(list(state_data), default=str),
        'temp_trend': json.dumps(list(temp_trend), default=str),
    }
    return render(request, 'dashboard/home.html', context)


def live_weather(request):
    """Live weather data view with auto-refreshing data."""
    stations = WeatherStation.objects.filter(is_active=True)

    # Latest record per station
    latest_records = []
    for station in stations[:20]:  # Limit for performance
        record = WeatherRecord.objects.filter(station=station).first()
        if record:
            latest_records.append({
                'station': station,
                'record': record,
            })

    context = {
        'latest_records': latest_records,
    }
    return render(request, 'dashboard/live_weather.html', context)


def national_overview(request):
    """National level weather overview with heatmaps and trends."""
    # State-wise averages
    states = WeatherStation.objects.values_list('state', flat=True).distinct()

    state_weather = []
    for state in states:
        daily = DailyAggregate.objects.filter(
            station__state=state,
            date__gte=(timezone.now() - timedelta(days=7)).date()
        ).aggregate(
            avg_temp=Avg('avg_temperature'),
            total_rain=Sum('total_rainfall'),
            max_wind=Max('max_wind_speed'),
        )
        daily['state'] = state
        # Get a representative station location
        station = WeatherStation.objects.filter(state=state).first()
        if station:
            daily['lat'] = station.latitude
            daily['lon'] = station.longitude
        state_weather.append(daily)

    context = {
        'state_weather': json.dumps(state_weather, default=str),
    }
    return render(request, 'dashboard/national_overview.html', context)
