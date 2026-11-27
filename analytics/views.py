from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Avg, Sum, Max, Min, Count, F, Q
from django.db.models.functions import TruncMonth, TruncDate
from django.utils import timezone
from datetime import timedelta
import json

from .models import WeatherStation, WeatherRecord, DailyAggregate, MonthlyAggregate, SparkJobLog


def analytics_home(request):
    """Main analytics page with Spark pipeline controls and data insights."""
    stations = WeatherStation.objects.filter(is_active=True)
    recent_jobs = SparkJobLog.objects.all()[:10]

    # Overall statistics
    stats = {
        'total_stations': WeatherStation.objects.count(),
        'active_stations': stations.count(),
        'total_records': WeatherRecord.objects.count(),
        'daily_aggregates': DailyAggregate.objects.count(),
        'monthly_aggregates': MonthlyAggregate.objects.count(),
    }

    context = {
        'stations': stations,
        'recent_jobs': recent_jobs,
        'stats': stats,
    }
    return render(request, 'analytics/analytics_home.html', context)


def station_detail(request, station_id):
    """Detailed analytics for a specific weather station."""
    station = WeatherStation.objects.get(station_id=station_id)
    daily_data = DailyAggregate.objects.filter(station=station).order_by('-date')[:90]

    # Temperature trend data for charts
    temp_data = list(daily_data.values('date', 'avg_temperature', 'min_temperature',
                                        'max_temperature', 'total_rainfall'))

    context = {
        'station': station,
        'daily_data': daily_data,
        'chart_data': json.dumps(temp_data, default=str),
    }
    return render(request, 'analytics/station_detail.html', context)


def state_analytics(request, state_name):
    """Analytics for all stations in a particular state."""
    stations = WeatherStation.objects.filter(state=state_name)
    
    # Average weather by state
    state_daily = DailyAggregate.objects.filter(
        station__state=state_name
    ).aggregate(
        avg_temp=Avg('avg_temperature'),
        total_rain=Sum('total_rainfall'),
        max_temp=Max('max_temperature'),
        min_temp=Min('min_temperature'),
    )

    monthly_trends = MonthlyAggregate.objects.filter(
        station__state=state_name
    ).values('year', 'month').annotate(
        avg_temp=Avg('avg_temperature'),
        total_rain=Sum('total_rainfall'),
        rainy_days=Sum('rainy_days'),
    ).order_by('year', 'month')

    context = {
        'state_name': state_name,
        'stations': stations,
        'state_daily': state_daily,
        'monthly_trends': json.dumps(list(monthly_trends), default=str),
    }
    return render(request, 'analytics/state_analytics.html', context)


def spark_jobs(request):
    """View and manage Spark pipeline jobs."""
    jobs = SparkJobLog.objects.all()[:50]
    context = {'jobs': jobs}
    return render(request, 'analytics/spark_jobs.html', context)


def comparative_analysis(request):
    """Compare weather data across multiple stations/states."""
    states = WeatherStation.objects.values_list('state', flat=True).distinct().order_by('state')

    # State-wise aggregated stats
    state_stats = []
    for state in states:
        stats = DailyAggregate.objects.filter(station__state=state).aggregate(
            avg_temp=Avg('avg_temperature'),
            total_rain=Sum('total_rainfall'),
            avg_wind=Avg('avg_wind_speed'),
        )
        stats['state'] = state
        state_stats.append(stats)

    context = {
        'states': states,
        'state_stats': json.dumps(state_stats, default=str),
    }
    return render(request, 'analytics/comparative.html', context)
