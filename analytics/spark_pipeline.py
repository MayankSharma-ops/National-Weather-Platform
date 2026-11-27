"""
Spark Big Data Pipeline for Weather Data Processing.

This module provides PySpark-based processing pipelines for:
- Ingesting raw weather data (CSV/JSON)
- Computing daily and monthly aggregates
- Detecting weather anomalies
- Correlating weather patterns with disaster events
"""
import os
import json
from datetime import datetime, timedelta

try:
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    from pyspark.sql.window import Window
    from pyspark.sql.types import (
        StructType, StructField, StringType, FloatType,
        IntegerType, TimestampType, DoubleType
    )
    SPARK_AVAILABLE = True
except ImportError:
    SPARK_AVAILABLE = False

from django.conf import settings


def get_spark_session():
    """Create or get an existing SparkSession."""
    if not SPARK_AVAILABLE:
        raise ImportError(
            "PySpark is not installed. Install it with: pip install pyspark"
        )

    spark = SparkSession.builder \
        .appName(settings.SPARK_CONFIG['APP_NAME']) \
        .master(settings.SPARK_CONFIG['MASTER']) \
        .config("spark.sql.legacy.timeParserPolicy", "LEGACY") \
        .config("spark.driver.memory", "2g") \
        .getOrCreate()

    return spark


# Schema for raw weather CSV data
WEATHER_SCHEMA = StructType([
    StructField("station_id", StringType(), False),
    StructField("timestamp", StringType(), False),
    StructField("temperature", DoubleType(), True),
    StructField("humidity", DoubleType(), True),
    StructField("pressure", DoubleType(), True),
    StructField("wind_speed", DoubleType(), True),
    StructField("wind_direction", DoubleType(), True),
    StructField("rainfall", DoubleType(), True),
    StructField("visibility", DoubleType(), True),
    StructField("cloud_cover", IntegerType(), True),
    StructField("dew_point", DoubleType(), True),
    StructField("uv_index", DoubleType(), True),
    StructField("weather_condition", StringType(), True),
])


class WeatherDataPipeline:
    """Main Spark pipeline for weather data processing."""

    def __init__(self):
        self.spark = get_spark_session()
        self.data_dir = settings.SPARK_CONFIG['DATA_DIR']
        self.output_dir = settings.SPARK_CONFIG['OUTPUT_DIR']

    def ingest_csv(self, file_path):
        """
        Ingest raw weather CSV data into Spark DataFrame.
        Returns cleaned DataFrame.
        """
        df = self.spark.read.csv(
            file_path,
            header=True,
            schema=WEATHER_SCHEMA
        )

        # Clean data: parse timestamps, remove nulls on key fields
        df_clean = df \
            .withColumn("timestamp", F.to_timestamp("timestamp", "yyyy-MM-dd HH:mm:ss")) \
            .filter(F.col("station_id").isNotNull()) \
            .filter(F.col("timestamp").isNotNull()) \
            .withColumn("temperature",
                        F.when(F.col("temperature").between(-60, 60), F.col("temperature"))
                        .otherwise(None)) \
            .withColumn("humidity",
                        F.when(F.col("humidity").between(0, 100), F.col("humidity"))
                        .otherwise(None)) \
            .withColumn("rainfall",
                        F.when(F.col("rainfall") >= 0, F.col("rainfall"))
                        .otherwise(F.lit(0.0))) \
            .dropDuplicates(["station_id", "timestamp"])

        return df_clean

    def compute_daily_aggregates(self, df):
        """
        Compute daily weather aggregates per station.
        Input: cleaned weather records DataFrame.
        Output: daily aggregate DataFrame.
        """
        df_with_date = df.withColumn("date", F.to_date("timestamp"))

        daily = df_with_date.groupBy("station_id", "date").agg(
            F.avg("temperature").alias("avg_temperature"),
            F.min("temperature").alias("min_temperature"),
            F.max("temperature").alias("max_temperature"),
            F.avg("humidity").alias("avg_humidity"),
            F.sum("rainfall").alias("total_rainfall"),
            F.avg("wind_speed").alias("avg_wind_speed"),
            F.max("wind_speed").alias("max_wind_speed"),
            F.avg("pressure").alias("avg_pressure"),
            # Find dominant weather condition (mode)
            F.first("weather_condition").alias("dominant_condition"),
            # Data quality: fraction of non-null temperature readings
            (F.count("temperature") / F.count("*")).alias("data_quality_score"),
        )

        return daily

    def compute_monthly_aggregates(self, df):
        """
        Compute monthly weather aggregates per station.
        """
        df_with_month = df.withColumn("year", F.year("timestamp")) \
                          .withColumn("month", F.month("timestamp")) \
                          .withColumn("date", F.to_date("timestamp"))

        monthly = df_with_month.groupBy("station_id", "year", "month").agg(
            F.avg("temperature").alias("avg_temperature"),
            F.min("temperature").alias("min_temperature"),
            F.max("temperature").alias("max_temperature"),
            F.avg("humidity").alias("avg_humidity"),
            F.sum("rainfall").alias("total_rainfall"),
            F.avg("wind_speed").alias("avg_wind_speed"),
            F.max("wind_speed").alias("max_wind_speed"),
            F.countDistinct(
                F.when(F.col("rainfall") > 2.5, F.to_date("timestamp"))
            ).alias("rainy_days"),
            F.countDistinct(
                F.when(F.col("weather_condition") == "clear", F.to_date("timestamp"))
            ).alias("clear_days"),
            F.countDistinct(
                F.when(F.col("weather_condition").isin("stormy", "thunderstorm"),
                       F.to_date("timestamp"))
            ).alias("storm_days"),
        )

        return monthly

    def detect_anomalies(self, df):
        """
        Detect weather anomalies using statistical methods.
        Uses z-score on temperature, rainfall, and wind speed.
        """
        window = Window.partitionBy("station_id").orderBy("timestamp") \
                        .rowsBetween(-30, 0)  # 30-record rolling window

        df_stats = df \
            .withColumn("temp_mean", F.avg("temperature").over(window)) \
            .withColumn("temp_std", F.stddev("temperature").over(window)) \
            .withColumn("rain_mean", F.avg("rainfall").over(window)) \
            .withColumn("rain_std", F.stddev("rainfall").over(window)) \
            .withColumn("wind_mean", F.avg("wind_speed").over(window)) \
            .withColumn("wind_std", F.stddev("wind_speed").over(window))

        # Anomaly if z-score > 3
        anomalies = df_stats \
            .withColumn("temp_zscore",
                        F.when(F.col("temp_std") > 0,
                               F.abs((F.col("temperature") - F.col("temp_mean")) / F.col("temp_std")))
                        .otherwise(0)) \
            .withColumn("rain_zscore",
                        F.when(F.col("rain_std") > 0,
                               F.abs((F.col("rainfall") - F.col("rain_mean")) / F.col("rain_std")))
                        .otherwise(0)) \
            .withColumn("wind_zscore",
                        F.when(F.col("wind_std") > 0,
                               F.abs((F.col("wind_speed") - F.col("wind_mean")) / F.col("wind_std")))
                        .otherwise(0)) \
            .withColumn("is_anomaly",
                        (F.col("temp_zscore") > 3) |
                        (F.col("rain_zscore") > 3) |
                        (F.col("wind_zscore") > 3)) \
            .filter(F.col("is_anomaly") == True) \
            .select("station_id", "timestamp", "temperature", "rainfall",
                    "wind_speed", "temp_zscore", "rain_zscore", "wind_zscore")

        return anomalies

    def compute_disaster_risk_index(self, df):
        """
        Compute a disaster risk index based on multiple weather parameters.
        High risk indicators:
        - Extreme rainfall (>100mm/day)
        - Very high wind speeds (>80 km/h)
        - Rapid pressure drops
        - Very high/low temperatures
        """
        df_with_date = df.withColumn("date", F.to_date("timestamp"))

        window_pressure = Window.partitionBy("station_id").orderBy("timestamp") \
                                .rowsBetween(-6, 0)  # 6-hour window

        risk_df = df \
            .withColumn("pressure_change",
                        F.col("pressure") - F.first("pressure").over(window_pressure)) \
            .withColumn("date", F.to_date("timestamp"))

        daily_risk = risk_df.groupBy("station_id", "date").agg(
            F.sum("rainfall").alias("daily_rainfall"),
            F.max("wind_speed").alias("max_wind"),
            F.min("pressure_change").alias("max_pressure_drop"),
            F.max("temperature").alias("max_temp"),
            F.min("temperature").alias("min_temp"),
        )

        # Compute composite risk index (0-100)
        risk_scored = daily_risk \
            .withColumn("flood_risk",
                        F.when(F.col("daily_rainfall") > 200, 100)
                        .when(F.col("daily_rainfall") > 100, 75)
                        .when(F.col("daily_rainfall") > 50, 50)
                        .when(F.col("daily_rainfall") > 25, 25)
                        .otherwise(0)) \
            .withColumn("cyclone_risk",
                        F.when(F.col("max_wind") > 120, 100)
                        .when(F.col("max_wind") > 80, 75)
                        .when(F.col("max_wind") > 60, 50)
                        .when(F.col("max_wind") > 40, 25)
                        .otherwise(0)) \
            .withColumn("heatwave_risk",
                        F.when(F.col("max_temp") > 48, 100)
                        .when(F.col("max_temp") > 45, 75)
                        .when(F.col("max_temp") > 42, 50)
                        .when(F.col("max_temp") > 40, 25)
                        .otherwise(0)) \
            .withColumn("coldwave_risk",
                        F.when(F.col("min_temp") < -10, 100)
                        .when(F.col("min_temp") < -5, 75)
                        .when(F.col("min_temp") < 0, 50)
                        .when(F.col("min_temp") < 5, 25)
                        .otherwise(0)) \
            .withColumn("composite_risk",
                        (F.col("flood_risk") * 0.35 +
                         F.col("cyclone_risk") * 0.30 +
                         F.col("heatwave_risk") * 0.20 +
                         F.col("coldwave_risk") * 0.15))

        return risk_scored

    def save_to_parquet(self, df, output_name):
        """Save processed DataFrame as Parquet for efficient storage."""
        output_path = os.path.join(self.output_dir, output_name)
        df.write.mode("overwrite").parquet(output_path)
        return output_path

    def save_to_json(self, df, output_name):
        """Save DataFrame as JSON for web consumption."""
        output_path = os.path.join(self.output_dir, output_name)
        df.write.mode("overwrite").json(output_path)
        return output_path

    def run_full_pipeline(self, input_file):
        """
        Run the complete ETL pipeline:
        1. Ingest and clean CSV data
        2. Compute daily aggregates
        3. Compute monthly aggregates
        4. Detect anomalies
        5. Compute disaster risk indices
        """
        results = {}

        # Step 1: Ingest
        print("[Pipeline] Step 1: Ingesting data...")
        df_clean = self.ingest_csv(input_file)
        record_count = df_clean.count()
        results['records_ingested'] = record_count
        print(f"[Pipeline] Ingested {record_count} records")

        # Step 2: Daily aggregates
        print("[Pipeline] Step 2: Computing daily aggregates...")
        daily_df = self.compute_daily_aggregates(df_clean)
        self.save_to_parquet(daily_df, "daily_aggregates")
        results['daily_aggregates'] = daily_df.count()

        # Step 3: Monthly aggregates
        print("[Pipeline] Step 3: Computing monthly aggregates...")
        monthly_df = self.compute_monthly_aggregates(df_clean)
        self.save_to_parquet(monthly_df, "monthly_aggregates")
        results['monthly_aggregates'] = monthly_df.count()

        # Step 4: Anomaly detection
        print("[Pipeline] Step 4: Detecting anomalies...")
        anomalies_df = self.detect_anomalies(df_clean)
        self.save_to_json(anomalies_df, "anomalies")
        results['anomalies_detected'] = anomalies_df.count()

        # Step 5: Disaster risk
        print("[Pipeline] Step 5: Computing disaster risk indices...")
        risk_df = self.compute_disaster_risk_index(df_clean)
        self.save_to_parquet(risk_df, "disaster_risk")
        results['risk_assessments'] = risk_df.count()

        print("[Pipeline] Pipeline completed successfully!")
        return results

    def stop(self):
        """Stop the Spark session."""
        if self.spark:
            self.spark.stop()
