"""
Management command to generate realistic sample weather data for demonstration.
Generates weather stations, records, daily/monthly aggregates, disaster events, and alerts.
"""
import random
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from analytics.models import WeatherStation, WeatherRecord, DailyAggregate, MonthlyAggregate, SparkJobLog
from disasters.models import DisasterEvent, DisasterAlert, DisasterImpactReport


# Realistic Indian weather stations
STATIONS_DATA = [
    {"station_id": "IMD-DEL-001", "name": "Safdarjung Observatory", "state": "Delhi", "city": "New Delhi", "lat": 28.5849, "lon": 77.2089, "elev": 216},
    {"station_id": "IMD-MUM-001", "name": "Colaba Observatory", "state": "Maharashtra", "city": "Mumbai", "lat": 18.9067, "lon": 72.8147, "elev": 11},
    {"station_id": "IMD-CHN-001", "name": "Nungambakkam Station", "state": "Tamil Nadu", "city": "Chennai", "lat": 13.0674, "lon": 80.2376, "elev": 16},
    {"station_id": "IMD-KOL-001", "name": "Alipore Observatory", "state": "West Bengal", "city": "Kolkata", "lat": 22.5354, "lon": 88.3390, "elev": 6},
    {"station_id": "IMD-BLR-001", "name": "HAL Airport Station", "state": "Karnataka", "city": "Bengaluru", "lat": 12.9499, "lon": 77.6682, "elev": 920},
    {"station_id": "IMD-HYD-001", "name": "Begumpet Station", "state": "Telangana", "city": "Hyderabad", "lat": 17.4489, "lon": 78.4671, "elev": 545},
    {"station_id": "IMD-AHM-001", "name": "Ahmedabad Station", "state": "Gujarat", "city": "Ahmedabad", "lat": 23.0671, "lon": 72.6230, "elev": 55},
    {"station_id": "IMD-JPR-001", "name": "Jaipur Station", "state": "Rajasthan", "city": "Jaipur", "lat": 26.8290, "lon": 75.8060, "elev": 431},
    {"station_id": "IMD-LKN-001", "name": "Lucknow Station", "state": "Uttar Pradesh", "city": "Lucknow", "lat": 26.7536, "lon": 80.8872, "elev": 128},
    {"station_id": "IMD-PAT-001", "name": "Patna Station", "state": "Bihar", "city": "Patna", "lat": 25.6093, "lon": 85.0820, "elev": 60},
    {"station_id": "IMD-BHP-001", "name": "Bhopal Station", "state": "Madhya Pradesh", "city": "Bhopal", "lat": 23.2644, "lon": 77.4116, "elev": 523},
    {"station_id": "IMD-GWH-001", "name": "Guwahati Station", "state": "Assam", "city": "Guwahati", "lat": 26.1072, "lon": 91.5860, "elev": 54},
    {"station_id": "IMD-TVM-001", "name": "Thiruvananthapuram Station", "state": "Kerala", "city": "Thiruvananthapuram", "lat": 8.4835, "lon": 76.9494, "elev": 64},
    {"station_id": "IMD-PUN-001", "name": "Shivajinagar Station", "state": "Maharashtra", "city": "Pune", "lat": 18.5314, "lon": 73.8446, "elev": 559},
    {"station_id": "IMD-SHL-001", "name": "Shillong Station", "state": "Meghalaya", "city": "Shillong", "lat": 25.5760, "lon": 91.8933, "elev": 1598},
    {"station_id": "IMD-DRD-001", "name": "Dehradun Station", "state": "Uttarakhand", "city": "Dehradun", "lat": 30.3255, "lon": 78.0421, "elev": 682},
    {"station_id": "IMD-CHG-001", "name": "Chandigarh Station", "state": "Chandigarh", "city": "Chandigarh", "lat": 30.7352, "lon": 76.7682, "elev": 321},
    {"station_id": "IMD-GOA-001", "name": "Panaji Station", "state": "Goa", "city": "Panaji", "lat": 15.4005, "lon": 73.8784, "elev": 7},
    {"station_id": "IMD-RCH-001", "name": "Ranchi Station", "state": "Jharkhand", "city": "Ranchi", "lat": 23.3176, "lon": 85.3237, "elev": 651},
    {"station_id": "IMD-BBN-001", "name": "Bhubaneswar Station", "state": "Odisha", "city": "Bhubaneswar", "lat": 20.2504, "lon": 85.8300, "elev": 45},
]

# Realistic disaster events for India
DISASTER_EVENTS_DATA = [
    {"title": "Kerala Floods 2024", "type": "flood", "severity": 5, "state": "Kerala", "district": "Wayanad",
     "lat": 11.6854, "lon": 76.1320, "affected": 5400000, "casualties": 483, "loss": 40000,
     "desc": "Devastating floods caused by heavy monsoon rainfall affecting multiple districts in Kerala."},
    {"title": "Cyclone Michaung", "type": "cyclone", "severity": 4, "state": "Tamil Nadu", "district": "Chennai",
     "lat": 13.0827, "lon": 80.2707, "affected": 2000000, "casualties": 17, "loss": 15000,
     "desc": "Severe cyclonic storm causing massive flooding in Chennai and surrounding areas."},
    {"title": "Rajasthan Heat Wave", "type": "heatwave", "severity": 4, "state": "Rajasthan", "district": "Barmer",
     "lat": 25.7521, "lon": 71.4239, "affected": 800000, "casualties": 56, "loss": 2000,
     "desc": "Extreme heat wave with temperatures exceeding 48°C across western Rajasthan."},
    {"title": "Assam Floods", "type": "flood", "severity": 4, "state": "Assam", "district": "Silchar",
     "lat": 24.8333, "lon": 92.7789, "affected": 3000000, "casualties": 189, "loss": 12000,
     "desc": "Annual monsoon flooding affecting Brahmaputra basin districts in Assam."},
    {"title": "Uttarakhand Cloudburst", "type": "cloudburst", "severity": 5, "state": "Uttarakhand", "district": "Chamoli",
     "lat": 30.4027, "lon": 79.3270, "affected": 150000, "casualties": 72, "loss": 5000,
     "desc": "Devastating cloudburst causing flash floods and landslides in Chamoli district."},
    {"title": "Bihar Flood Emergency", "type": "flood", "severity": 4, "state": "Bihar", "district": "Darbhanga",
     "lat": 26.1542, "lon": 85.8918, "affected": 7000000, "casualties": 134, "loss": 8000,
     "desc": "Severe flooding due to overflowing rivers affecting North Bihar districts."},
    {"title": "Gujarat Cyclone Biparjoy", "type": "cyclone", "severity": 4, "state": "Gujarat", "district": "Kutch",
     "lat": 23.2420, "lon": 69.6669, "affected": 1500000, "casualties": 8, "loss": 10000,
     "desc": "Very severe cyclonic storm making landfall in Gujarat coast."},
    {"title": "Odisha Thunderstorm", "type": "thunderstorm", "severity": 3, "state": "Odisha", "district": "Balasore",
     "lat": 21.5000, "lon": 86.9333, "affected": 300000, "casualties": 23, "loss": 1500,
     "desc": "Severe thunderstorm with lightning causing widespread damage."},
    {"title": "Delhi Cold Wave", "type": "coldwave", "severity": 3, "state": "Delhi", "district": "",
     "lat": 28.6139, "lon": 77.2090, "affected": 2000000, "casualties": 45, "loss": 500,
     "desc": "Severe cold wave gripping North India with temperatures dropping below 3°C."},
    {"title": "Maharashtra Drought", "type": "drought", "severity": 3, "state": "Maharashtra", "district": "Marathwada",
     "lat": 19.2812, "lon": 76.2520, "affected": 4000000, "casualties": 0, "loss": 25000,
     "desc": "Severe drought conditions in Marathwada region due to deficit rainfall."},
    {"title": "West Bengal Cyclone Amphan", "type": "cyclone", "severity": 5, "state": "West Bengal", "district": "South 24 Parganas",
     "lat": 22.1667, "lon": 88.4333, "affected": 10000000, "casualties": 98, "loss": 100000,
     "desc": "Super cyclone causing unprecedented damage in coastal West Bengal."},
    {"title": "Himachal Pradesh Landslides", "type": "landslide", "severity": 4, "state": "Himachal Pradesh", "district": "Shimla",
     "lat": 31.1048, "lon": 77.1734, "affected": 200000, "casualties": 44, "loss": 7000,
     "desc": "Multiple landslides triggered by heavy rainfall in hill districts."},
]


class Command(BaseCommand):
    help = 'Generate realistic sample weather data for demonstration'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=90, help='Number of days of data to generate')
        parser.add_argument('--clear', action='store_true', help='Clear existing data before generating')

    def handle(self, *args, **options):
        days = options['days']
        
        if options['clear']:
            self.stdout.write("Clearing existing data...")
            WeatherRecord.objects.all().delete()
            DailyAggregate.objects.all().delete()
            MonthlyAggregate.objects.all().delete()
            DisasterImpactReport.objects.all().delete()
            DisasterAlert.objects.all().delete()
            DisasterEvent.objects.all().delete()
            SparkJobLog.objects.all().delete()
            WeatherStation.objects.all().delete()

        self.stdout.write(self.style.WARNING(f"Generating sample data for {days} days..."))

        # 1. Create Weather Stations
        self.stdout.write("Creating weather stations...")
        stations = []
        for s_data in STATIONS_DATA:
            station, created = WeatherStation.objects.get_or_create(
                station_id=s_data['station_id'],
                defaults={
                    'name': s_data['name'],
                    'state': s_data['state'],
                    'city': s_data['city'],
                    'latitude': s_data['lat'],
                    'longitude': s_data['lon'],
                    'elevation': s_data['elev'],
                    'is_active': True,
                    'installed_date': datetime(2020, 1, 1).date(),
                }
            )
            stations.append(station)
        self.stdout.write(self.style.SUCCESS(f"  Created {len(stations)} stations"))

        # 2. Generate Weather Records
        self.stdout.write("Generating weather records...")
        now = timezone.now()
        conditions = ['clear', 'cloudy', 'rainy', 'stormy', 'foggy', 'hazy', 'thunderstorm']
        records_created = 0

        for station in stations:
            # Base climate parameters per station (realistic)
            base_temp = self._get_base_temp(station.state)
            base_humidity = self._get_base_humidity(station.state)
            base_rain_prob = self._get_rain_probability(station.state)

            records_batch = []
            for day_offset in range(days):
                date = now - timedelta(days=day_offset)
                # Generate 4 readings per day (every 6 hours)
                for hour in [0, 6, 12, 18]:
                    ts = date.replace(hour=hour, minute=0, second=0, microsecond=0)
                    
                    # Seasonal variation
                    month = ts.month
                    seasonal_temp = self._seasonal_temp_adjust(month, base_temp)
                    
                    # Daily variation (warmer at noon)
                    daily_var = -3 if hour in [0, 6] else (5 if hour == 12 else 1)
                    
                    temp = seasonal_temp + daily_var + random.gauss(0, 2)
                    humidity = min(100, max(10, base_humidity + random.gauss(0, 10)))
                    pressure = 1013 + random.gauss(0, 5) - (station.elevation or 0) * 0.12
                    wind_speed = max(0, random.gauss(12, 8))
                    wind_dir = random.uniform(0, 360)
                    
                    # Rainfall based on season and probability
                    is_monsoon = month in [6, 7, 8, 9]
                    rain_prob = base_rain_prob * (3 if is_monsoon else 0.3)
                    rainfall = max(0, random.expovariate(0.5) * 10) if random.random() < rain_prob else 0
                    
                    visibility = max(0.5, random.gauss(8, 3))
                    cloud_cover = min(100, max(0, int(random.gauss(40, 25))))
                    dew_point = temp - ((100 - humidity) / 5)
                    uv_index = max(0, random.gauss(6, 3)) if hour == 12 else max(0, random.gauss(2, 1))
                    
                    condition = random.choice(conditions)
                    if rainfall > 10:
                        condition = 'rainy'
                    elif rainfall > 30:
                        condition = 'stormy'
                    elif wind_speed > 50:
                        condition = 'stormy'
                    elif humidity > 90 and visibility < 2:
                        condition = 'foggy'
                    elif cloud_cover < 20:
                        condition = 'clear'

                    records_batch.append(WeatherRecord(
                        station=station,
                        timestamp=ts,
                        temperature=round(temp, 1),
                        humidity=round(humidity, 1),
                        pressure=round(pressure, 1),
                        wind_speed=round(wind_speed, 1),
                        wind_direction=round(wind_dir, 0),
                        rainfall=round(rainfall, 1),
                        visibility=round(visibility, 1),
                        cloud_cover=cloud_cover,
                        dew_point=round(dew_point, 1),
                        uv_index=round(uv_index, 1),
                        weather_condition=condition,
                    ))

            WeatherRecord.objects.bulk_create(records_batch, ignore_conflicts=True)
            records_created += len(records_batch)

        self.stdout.write(self.style.SUCCESS(f"  Created {records_created} weather records"))

        # 3. Generate Daily Aggregates
        self.stdout.write("Generating daily aggregates...")
        daily_count = 0
        for station in stations:
            for day_offset in range(days):
                date = (now - timedelta(days=day_offset)).date()
                records = WeatherRecord.objects.filter(station=station, timestamp__date=date)
                if records.exists():
                    temps = [r.temperature for r in records if r.temperature is not None]
                    humidities = [r.humidity for r in records if r.humidity is not None]
                    winds = [r.wind_speed for r in records if r.wind_speed is not None]
                    pressures = [r.pressure for r in records if r.pressure is not None]
                    rains = [r.rainfall for r in records]
                    
                    if temps:
                        DailyAggregate.objects.get_or_create(
                            station=station,
                            date=date,
                            defaults={
                                'avg_temperature': round(sum(temps)/len(temps), 1),
                                'min_temperature': round(min(temps), 1),
                                'max_temperature': round(max(temps), 1),
                                'avg_humidity': round(sum(humidities)/len(humidities), 1) if humidities else None,
                                'total_rainfall': round(sum(rains), 1),
                                'avg_wind_speed': round(sum(winds)/len(winds), 1) if winds else None,
                                'max_wind_speed': round(max(winds), 1) if winds else None,
                                'avg_pressure': round(sum(pressures)/len(pressures), 1) if pressures else None,
                                'dominant_condition': records.first().weather_condition,
                                'data_quality_score': round(len(temps) / records.count(), 2),
                            }
                        )
                        daily_count += 1

        self.stdout.write(self.style.SUCCESS(f"  Created {daily_count} daily aggregates"))

        # 4. Generate Monthly Aggregates
        self.stdout.write("Generating monthly aggregates...")
        monthly_count = 0
        for station in stations:
            monthly_data = {}
            for agg in DailyAggregate.objects.filter(station=station):
                key = (agg.date.year, agg.date.month)
                if key not in monthly_data:
                    monthly_data[key] = {
                        'temps': [], 'rains': [], 'winds': [],
                        'min_temps': [], 'max_temps': [],
                        'rainy': 0, 'clear': 0, 'storm': 0
                    }
                if agg.avg_temperature:
                    monthly_data[key]['temps'].append(agg.avg_temperature)
                if agg.min_temperature:
                    monthly_data[key]['min_temps'].append(agg.min_temperature)
                if agg.max_temperature:
                    monthly_data[key]['max_temps'].append(agg.max_temperature)
                monthly_data[key]['rains'].append(agg.total_rainfall)
                if agg.avg_wind_speed:
                    monthly_data[key]['winds'].append(agg.avg_wind_speed)
                if agg.total_rainfall > 2.5:
                    monthly_data[key]['rainy'] += 1
                if agg.dominant_condition == 'clear':
                    monthly_data[key]['clear'] += 1
                if agg.dominant_condition in ['stormy', 'thunderstorm']:
                    monthly_data[key]['storm'] += 1

            for (year, month), data in monthly_data.items():
                if data['temps']:
                    MonthlyAggregate.objects.get_or_create(
                        station=station,
                        year=year,
                        month=month,
                        defaults={
                            'avg_temperature': round(sum(data['temps'])/len(data['temps']), 1),
                            'min_temperature': round(min(data['min_temps']), 1) if data['min_temps'] else None,
                            'max_temperature': round(max(data['max_temps']), 1) if data['max_temps'] else None,
                            'avg_humidity': None,
                            'total_rainfall': round(sum(data['rains']), 1),
                            'avg_wind_speed': round(sum(data['winds'])/len(data['winds']), 1) if data['winds'] else None,
                            'max_wind_speed': round(max(data['winds']), 1) if data['winds'] else None,
                            'rainy_days': data['rainy'],
                            'clear_days': data['clear'],
                            'storm_days': data['storm'],
                        }
                    )
                    monthly_count += 1

        self.stdout.write(self.style.SUCCESS(f"  Created {monthly_count} monthly aggregates"))

        # 5. Create Disaster Events
        self.stdout.write("Creating disaster events...")
        disaster_count = 0
        for d_data in DISASTER_EVENTS_DATA:
            start_date = now - timedelta(days=random.randint(30, 365))
            duration = random.randint(2, 15)
            event, created = DisasterEvent.objects.get_or_create(
                title=d_data['title'],
                defaults={
                    'disaster_type': d_data['type'],
                    'severity': d_data['severity'],
                    'description': d_data['desc'],
                    'state': d_data['state'],
                    'district': d_data['district'],
                    'latitude': d_data['lat'],
                    'longitude': d_data['lon'],
                    'start_date': start_date,
                    'end_date': start_date + timedelta(days=duration),
                    'affected_population': d_data['affected'],
                    'casualties': d_data['casualties'],
                    'economic_loss_crores': d_data['loss'],
                    'source': random.choice(['NDMA', 'IMD', 'State SDMA', 'CWC']),
                    'is_verified': True,
                }
            )
            # Link to nearby stations
            nearby = WeatherStation.objects.filter(state=d_data['state'])
            event.affected_stations.set(nearby)
            
            # Create impact report
            if created:
                DisasterImpactReport.objects.get_or_create(
                    event=event,
                    defaults={
                        'houses_damaged': random.randint(1000, 50000),
                        'houses_destroyed': random.randint(100, 5000),
                        'crops_affected_hectares': random.uniform(1000, 100000),
                        'roads_damaged_km': random.uniform(10, 500),
                        'bridges_damaged': random.randint(0, 50),
                        'schools_affected': random.randint(10, 500),
                        'hospitals_affected': random.randint(0, 20),
                        'power_outage_hours': random.uniform(6, 72),
                        'water_supply_disrupted': random.choice([True, False]),
                        'rescue_operations': random.randint(10, 200),
                        'relief_camps': random.randint(5, 100),
                        'people_evacuated': random.randint(10000, 500000),
                        'relief_distributed_crores': random.uniform(10, 500),
                    }
                )
            disaster_count += 1

        self.stdout.write(self.style.SUCCESS(f"  Created {disaster_count} disaster events"))

        # 6. Create Active Alerts
        self.stdout.write("Creating disaster alerts...")
        alert_data = [
            {"title": "Heavy Rainfall Warning - Kerala", "level": "red", "type": "flood", "severity": 4,
             "state": "Kerala", "districts": "Wayanad, Idukki, Kozhikode",
             "desc": "IMD issues red alert for extremely heavy rainfall (>20cm) in next 24 hours."},
            {"title": "Cyclone Watch - Odisha Coast", "level": "orange", "type": "cyclone", "severity": 3,
             "state": "Odisha", "districts": "Puri, Ganjam, Balasore",
             "desc": "Depression over Bay of Bengal likely to intensify into cyclonic storm. Coastal areas on alert."},
            {"title": "Heat Wave Alert - Rajasthan", "level": "yellow", "type": "heatwave", "severity": 2,
             "state": "Rajasthan", "districts": "Barmer, Jaisalmer, Bikaner, Jodhpur",
             "desc": "Temperature expected to exceed 45°C in western Rajasthan for next 3 days."},
            {"title": "Flood Warning - Bihar", "level": "orange", "type": "flood", "severity": 3,
             "state": "Bihar", "districts": "Darbhanga, Muzaffarpur, Sitamarhi",
             "desc": "Water levels in Kosi and Gandak rivers rising. Flood warning for North Bihar."},
        ]
        
        for a_data in alert_data:
            DisasterAlert.objects.get_or_create(
                title=a_data['title'],
                defaults={
                    'alert_level': a_data['level'],
                    'disaster_type': a_data['type'],
                    'severity': a_data['severity'],
                    'description': a_data['desc'],
                    'state': a_data['state'],
                    'districts': a_data['districts'],
                    'valid_until': now + timedelta(days=3),
                    'is_active': True,
                    'issued_by': 'IMD / NDMA',
                }
            )
        self.stdout.write(self.style.SUCCESS(f"  Created {len(alert_data)} alerts"))

        # 7. Create Spark Job Logs
        self.stdout.write("Creating Spark job logs...")
        job_types = ['ingest', 'aggregate_daily', 'aggregate_monthly', 'anomaly_detection', 'disaster_correlation']
        for i, jtype in enumerate(job_types):
            started = now - timedelta(hours=random.randint(1, 48))
            SparkJobLog.objects.get_or_create(
                job_name=f"Pipeline Run #{i+1} - {jtype}",
                defaults={
                    'job_type': jtype,
                    'status': 'completed',
                    'completed_at': started + timedelta(minutes=random.randint(2, 30)),
                    'records_processed': random.randint(10000, 500000),
                    'records_output': random.randint(1000, 50000),
                    'parameters': {'input': 'data/raw/', 'output': 'data/processed/'},
                }
            )
        self.stdout.write(self.style.SUCCESS(f"  Created {len(job_types)} Spark job logs"))

        self.stdout.write(self.style.SUCCESS("\n✅ Sample data generation complete!"))
        self.stdout.write(f"   Stations: {WeatherStation.objects.count()}")
        self.stdout.write(f"   Weather Records: {WeatherRecord.objects.count()}")
        self.stdout.write(f"   Daily Aggregates: {DailyAggregate.objects.count()}")
        self.stdout.write(f"   Monthly Aggregates: {MonthlyAggregate.objects.count()}")
        self.stdout.write(f"   Disaster Events: {DisasterEvent.objects.count()}")
        self.stdout.write(f"   Active Alerts: {DisasterAlert.objects.filter(is_active=True).count()}")
        self.stdout.write(f"   Spark Jobs: {SparkJobLog.objects.count()}")

    def _get_base_temp(self, state):
        """Return base temperature for a state."""
        hot = {'Rajasthan': 32, 'Gujarat': 30, 'Maharashtra': 28, 'Madhya Pradesh': 28,
               'Telangana': 29, 'Tamil Nadu': 30, 'Goa': 28}
        moderate = {'Delhi': 25, 'Uttar Pradesh': 26, 'Bihar': 27, 'Karnataka': 25,
                    'Odisha': 28, 'West Bengal': 27, 'Jharkhand': 26, 'Kerala': 27}
        cool = {'Uttarakhand': 18, 'Himachal Pradesh': 15, 'Meghalaya': 20,
                'Assam': 24, 'Chandigarh': 23}
        
        if state in hot: return hot[state]
        if state in moderate: return moderate[state]
        if state in cool: return cool[state]
        return 25

    def _get_base_humidity(self, state):
        """Return base humidity for a state."""
        humid = {'Kerala': 80, 'West Bengal': 75, 'Assam': 78, 'Goa': 75,
                 'Tamil Nadu': 72, 'Odisha': 70, 'Meghalaya': 78}
        dry = {'Rajasthan': 30, 'Gujarat': 40}
        return humid.get(state, dry.get(state, 55))

    def _get_rain_probability(self, state):
        """Return rain probability for a state."""
        rainy = {'Kerala': 0.4, 'Assam': 0.4, 'Meghalaya': 0.5, 'West Bengal': 0.3,
                 'Goa': 0.35, 'Odisha': 0.3}
        dry = {'Rajasthan': 0.05, 'Gujarat': 0.1}
        return rainy.get(state, dry.get(state, 0.2))

    def _seasonal_temp_adjust(self, month, base_temp):
        """Adjust temperature based on season."""
        # Indian seasons: Winter(Dec-Feb), Summer(Mar-May), Monsoon(Jun-Sep), Post-monsoon(Oct-Nov)
        adjustments = {1: -6, 2: -4, 3: 0, 4: 4, 5: 7, 6: 5, 7: 2, 8: 1, 9: 1, 10: -1, 11: -3, 12: -5}
        return base_temp + adjustments.get(month, 0)
