# National Weather Big Data Analytics Platform

## 🌦️ Disaster Management System

A comprehensive Django-based big data analytics platform for national weather monitoring, analysis, and disaster management. Features an Apache Spark pipeline for processing large-scale weather datasets and interactive dashboards for visualization.

---

## 📋 Table of Contents
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Setup & Installation](#setup--installation)
- [Running the Application](#running-the-application)
- [Project Structure](#project-structure)
- [API Endpoints](#api-endpoints)
- [Spark Pipeline](#spark-pipeline)

---

## ✨ Features

### 🌡️ Weather Analytics
- Real-time weather data monitoring from 20+ stations across India
- Temperature, humidity, rainfall, wind speed, and pressure tracking
- Daily and monthly aggregated statistics
- Station-wise and state-wise analytics
- Comparative analysis across states

### ⚡ Big Data Pipeline (Apache Spark)
- **Data Ingestion**: CSV/JSON weather data processing with schema validation
- **Data Cleaning**: Outlier removal, deduplication, type validation
- **Daily Aggregation**: Temperature, rainfall, wind averages per station per day
- **Monthly Aggregation**: Monthly statistics with rainy/clear/storm day counts
- **Anomaly Detection**: Z-score based weather anomaly identification
- **Disaster Risk Index**: Composite risk scoring for flood, cyclone, heatwave, coldwave

### 🚨 Disaster Management
- Disaster event tracking with severity levels (Low to Catastrophic)
- Active alert system (Green/Yellow/Orange/Red)
- Interactive disaster map with Leaflet.js
- Disaster impact reporting (casualties, economic loss, infrastructure damage)
- Risk analysis and high-risk state identification
- Weather-disaster correlation analysis

### 📊 Interactive Dashboards
- National overview dashboard with key metrics
- Chart.js powered visualizations (line, bar, doughnut, radar charts)
- State-wise weather heatmaps
- Disaster event timeline
- Spark pipeline job monitoring
- REST API for data access

---

## 🏗️ Architecture

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Data Sources│    │ Spark Pipeline│    │   Django     │    │  Dashboard   │
│  (IMD, NOAA, │───▶│  (PySpark)   │───▶│  Backend     │───▶│  (Chart.js,  │
│  OpenWeather)│    │  ETL + ML    │    │  REST API    │    │  Leaflet.js) │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
       │                   │                   │                    │
       │              ┌────┴────┐         ┌────┴────┐              │
       │              │ Parquet │         │ SQLite/ │              │
       └──────────────│  Files  │         │PostgreSQL│──────────────┘
                      └─────────┘         └─────────┘
```

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Django 4.2, Django REST Framework |
| Big Data | Apache Spark (PySpark) |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Frontend | Bootstrap 5, Chart.js, Leaflet.js |
| Data Processing | Pandas, NumPy, Scikit-learn |
| Task Queue | Celery + Redis (optional) |
| Visualization | Chart.js, Plotly, Matplotlib |

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.9+
- Java 8+ (for Spark)
- pip

### Installation Steps

```bash
# 1. Navigate to the project directory
cd djangoCAProject

# 2. Create a virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run database migrations
python manage.py makemigrations analytics disasters
python manage.py migrate

# 6. Create superuser (for admin panel)
python manage.py createsuperuser

# 7. Generate sample data
python manage.py generate_sample_data --days 90

# 8. Run the development server
python manage.py runserver
```

---

## 🖥️ Running the Application

```bash
# Start the development server
python manage.py runserver

# Access the application:
# Dashboard:    http://127.0.0.1:8000/
# Analytics:    http://127.0.0.1:8000/analytics/
# Disasters:    http://127.0.0.1:8000/disasters/
# API:          http://127.0.0.1:8000/api/
# Admin:        http://127.0.0.1:8000/admin/
```

---

## 📁 Project Structure

```
djangoCAProject/
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── README.md                    # This file
│
├── weather_platform/            # Main Django project
│   ├── settings.py              # Project settings
│   ├── urls.py                  # Root URL configuration
│   ├── wsgi.py                  # WSGI entry point
│   └── asgi.py                  # ASGI entry point
│
├── analytics/                   # Weather analytics & Spark pipeline app
│   ├── models.py                # WeatherStation, WeatherRecord, Aggregates
│   ├── views.py                 # Analytics views
│   ├── admin.py                 # Admin panel config
│   ├── spark_pipeline.py        # PySpark ETL pipeline
│   └── management/commands/
│       ├── generate_sample_data.py   # Sample data generator
│       └── run_spark_pipeline.py     # Spark pipeline runner
│
├── dashboard/                   # Dashboard app
│   ├── views.py                 # Dashboard, live weather, national overview
│   └── urls.py                  # Dashboard URLs
│
├── disasters/                   # Disaster management app
│   ├── models.py                # DisasterEvent, Alert, ImpactReport
│   ├── views.py                 # Disaster dashboard, map, risk analysis
│   └── urls.py                  # Disaster URLs
│
├── api/                         # REST API app
│   ├── serializers.py           # DRF serializers
│   ├── views.py                 # API viewsets & endpoints
│   └── urls.py                  # API URLs with router
│
├── templates/                   # HTML templates
│   ├── base.html                # Base layout with sidebar
│   ├── dashboard/               # Dashboard templates
│   ├── analytics/               # Analytics templates
│   └── disasters/               # Disaster templates
│
├── static/                      # Static files (CSS, JS, images)
└── data/                        # Data directory
    ├── raw/                     # Raw weather data files
    └── processed/               # Spark processed output
```

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/stations/` | GET | List all weather stations |
| `/api/records/` | GET | List weather records (filterable) |
| `/api/daily/` | GET | Daily aggregate data |
| `/api/monthly/` | GET | Monthly aggregate data |
| `/api/disasters/` | GET | Disaster events |
| `/api/alerts/` | GET | Disaster alerts |
| `/api/alerts/active/` | GET | Active alerts only |
| `/api/summary/` | GET | Dashboard summary statistics |
| `/api/state/<name>/` | GET | State-level weather summary |
| `/api/spark-jobs/` | GET | Spark pipeline job logs |

### Query Parameters
```
# Filter by station
/api/records/?station_id=IMD-DEL-001

# Filter by date range
/api/daily/?start_date=2024-01-01&end_date=2024-12-31

# Filter by state
/api/daily/?state=Kerala

# Filter disasters by type and severity
/api/disasters/?type=flood&severity=4
```

---

## ⚡ Spark Pipeline

### Pipeline Stages

1. **Data Ingestion** — Read CSV/JSON weather datasets with schema validation
2. **Data Cleaning** — Remove outliers, handle nulls, deduplicate records
3. **Daily Aggregation** — Compute daily min/max/avg temperature, total rainfall, wind stats
4. **Monthly Aggregation** — Monthly summaries with rainy/clear/storm day counts
5. **Anomaly Detection** — Z-score analysis to flag unusual weather patterns
6. **Disaster Risk Index** — Composite scoring (flood, cyclone, heatwave, coldwave risk)

### Running the Pipeline

```bash
# Run full pipeline on a CSV file
python manage.py run_spark_pipeline --input data/raw/weather.csv

# Run specific job type
python manage.py run_spark_pipeline --input data/raw/weather.csv --job-type aggregate_daily
python manage.py run_spark_pipeline --input data/raw/weather.csv --job-type anomaly_detection
```

---

## 📊 Data Sources

This platform is designed to work with public weather datasets:
- **India Meteorological Department (IMD)** — Official Indian weather data
- **NOAA** — National Oceanic and Atmospheric Administration datasets
- **OpenWeather API** — Real-time weather data
- **National Disaster Management Authority (NDMA)** — Disaster event data

---

## 👥 Contributors

- Developed as a CA Project on **National Weather Big Data Analytics Platform**
- Theme: **Disaster Management**

---

## 📄 License

This project is developed for educational purposes as part of a college assignment.
