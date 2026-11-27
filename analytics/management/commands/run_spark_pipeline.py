"""
Management command to run Apache Spark data processing pipeline.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from analytics.models import SparkJobLog


class Command(BaseCommand):
    help = 'Run Apache Spark big data processing pipeline on weather data'

    def add_arguments(self, parser):
        parser.add_argument('--input', type=str, help='Input CSV file path')
        parser.add_argument('--job-type', type=str, default='ingest',
                          choices=['ingest', 'aggregate_daily', 'aggregate_monthly',
                                   'anomaly_detection', 'disaster_correlation'],
                          help='Type of Spark job to run')

    def handle(self, *args, **options):
        job_type = options['job_type']
        input_file = options.get('input')

        self.stdout.write(self.style.WARNING(f"Starting Spark Pipeline: {job_type}"))

        # Create job log
        job = SparkJobLog.objects.create(
            job_name=f"Manual Run - {job_type}",
            job_type=job_type,
            status='running',
            parameters={'input': input_file or 'default', 'job_type': job_type},
        )

        try:
            from analytics.spark_pipeline import WeatherDataPipeline

            pipeline = WeatherDataPipeline()

            if job_type == 'ingest' and input_file:
                df = pipeline.ingest_csv(input_file)
                count = df.count()
                pipeline.save_to_parquet(df, 'cleaned_weather')
                job.records_processed = count
                job.records_output = count

            elif job_type == 'aggregate_daily' and input_file:
                df = pipeline.ingest_csv(input_file)
                daily = pipeline.compute_daily_aggregates(df)
                pipeline.save_to_parquet(daily, 'daily_aggregates')
                job.records_processed = df.count()
                job.records_output = daily.count()

            elif job_type == 'aggregate_monthly' and input_file:
                df = pipeline.ingest_csv(input_file)
                monthly = pipeline.compute_monthly_aggregates(df)
                pipeline.save_to_parquet(monthly, 'monthly_aggregates')
                job.records_processed = df.count()
                job.records_output = monthly.count()

            elif job_type == 'anomaly_detection' and input_file:
                df = pipeline.ingest_csv(input_file)
                anomalies = pipeline.detect_anomalies(df)
                pipeline.save_to_json(anomalies, 'anomalies')
                job.records_processed = df.count()
                job.records_output = anomalies.count()

            elif input_file:
                results = pipeline.run_full_pipeline(input_file)
                job.records_processed = results.get('records_ingested', 0)
                job.records_output = results.get('daily_aggregates', 0)
            else:
                self.stdout.write(self.style.WARNING(
                    "No input file specified. Use --input <file.csv> to process data."
                ))
                self.stdout.write("Example: python manage.py run_spark_pipeline --input data/raw/weather.csv")
                job.status = 'completed'
                job.error_message = 'No input file - demo mode'
                job.completed_at = timezone.now()
                job.save()
                return

            pipeline.stop()
            job.status = 'completed'
            job.completed_at = timezone.now()
            job.save()

            self.stdout.write(self.style.SUCCESS(
                f"Pipeline completed! Processed: {job.records_processed}, Output: {job.records_output}"
            ))

        except ImportError:
            job.status = 'failed'
            job.error_message = 'PySpark not installed. Install with: pip install pyspark'
            job.completed_at = timezone.now()
            job.save()
            self.stdout.write(self.style.ERROR(
                "PySpark is not installed. Install it with: pip install pyspark"
            ))

        except Exception as e:
            job.status = 'failed'
            job.error_message = str(e)
            job.completed_at = timezone.now()
            job.save()
            self.stdout.write(self.style.ERROR(f"Pipeline failed: {e}"))
