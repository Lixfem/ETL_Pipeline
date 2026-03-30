"""Main ETL Pipeline DAG"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.dates import days_ago
from datetime import timedelta
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# DAG default arguments
default_args = {
    "owner": "africa-tech-up",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "start_date": days_ago(1),
}

# DAG definition
dag = DAG(
    "etl_pipeline_main",
    default_args=default_args,
    description="Main ETL Pipeline - Extract, Transform, Load",
    schedule_interval="@daily",  # Run daily
    catchup=False,
)


# Task functions
def extract_web_data():
    """Extract data from books.toscrape.com"""
    try:
        from src.extractors.web_extractor import WebExtractor
        
        logger.info("Starting web extraction")
        extractor = WebExtractor()
        books = extractor.scrape_books(max_pages=3)
        
        # Save to temporary location
        import json
        filepath = "/tmp/books_data.json"
        with open(filepath, "w") as f:
            json.dump(books, f)
        
        logger.info(f"Web extraction completed. Saved {len(books)} books")
        return filepath
    except Exception as e:
        logger.error(f"Web extraction failed: {e}")
        raise


def extract_csv_data():
    """Extract data from CSV files"""
    try:
        from src.extractors.csv_extractor import CSVExtractor
        
        logger.info("Starting CSV extraction")
        extractor = CSVExtractor()
        
        # Extract from sample CSV if exists
        csv_dir = "/data/csv"
        if os.path.exists(csv_dir):
            results = extractor.extract_multiple(csv_dir)
            logger.info(f"CSV extraction completed. Found {len(results)} files")
        else:
            logger.warning(f"CSV directory not found: {csv_dir}")
        
        return True
    except Exception as e:
        logger.error(f"CSV extraction failed: {e}")
        raise


def extract_database_data():
    """Extract data from database"""
    try:
        logger.info("Starting database extraction")
        
        # Get connection string from environment
        db_conn = os.getenv("DB_CONNECTION_STRING", "")
        
        if not db_conn:
            logger.warning("Database connection string not configured")
            return True
        
        from src.extractors.db_extractor import DatabaseExtractor
        
        extractor = DatabaseExtractor(db_conn)
        tables = extractor.get_tables()
        logger.info(f"Found {len(tables)} tables in database")
        
        # Extract from first table as example
        if tables:
            records = extractor.extract_table(tables[0], limit=100)
            logger.info(f"Extracted {len(records)} records from {tables[0]}")
        
        extractor.close()
        return True
    except Exception as e:
        logger.error(f"Database extraction failed: {e}")
        # Don't fail if database is not available
        logger.warning("Continuing without database extraction")
        return True


def transform_data():
    """Transform extracted data using Spark"""
    try:
        from src.transformers.data_transformer import DataTransformer
        
        logger.info("Starting data transformation")
        
        # Read extracted data
        import json
        filepath = "/tmp/books_data.json"
        
        if not os.path.exists(filepath):
            logger.warning(f"Data file not found: {filepath}")
            return True
        
        with open(filepath, "r") as f:
            data = json.load(f)
        
        # Initialize transformer
        transformer = DataTransformer()
        
        # Create DataFrame
        df = transformer.create_dataframe(data)
        
        # Clean data
        df = transformer.clean_data(df)
        
        # Deduplicate
        df = transformer.deduplicate(df)
        
        # Add partitions
        df = transformer.add_partitions(df, ["year", "month", "day"])
        
        # Get statistics
        stats = transformer.get_stats(df)
        logger.info(f"Transformation completed. Stats: {stats}")
        
        # Save for loading
        df.write.mode("overwrite").parquet("/tmp/transformed_data.parquet")
        
        transformer.stop()
        return True
    except Exception as e:
        logger.error(f"Transformation failed: {e}")
        raise


def load_to_minio():
    """Load transformed data to MinIO"""
    try:
        from src.loaders.minio_loader import MinIOLoader
        
        logger.info("Starting data loading to MinIO")
        
        # Initialize MinIO client
        endpoint = os.getenv("MINIO_ENDPOINT", "localhost:9000")
        access_key = os.getenv("MINIO_ROOT_USER", "minioadmin")
        secret_key = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin123")
        
        loader = MinIOLoader(endpoint, access_key, secret_key)
        
        # Create bucket
        loader.create_bucket_if_not_exists("etl-data")
        
        # Upload transformed data
        from datetime import datetime
        object_name = f"books/transformed/{datetime.now().strftime('%Y/%m/%d/books.parquet')}"
        
        logger.info(f"Uploading to {object_name}")
        loader.upload_file("/tmp/transformed_data.parquet", "etl-data", object_name)
        
        logger.info("Loading to MinIO completed")
        return True
    except Exception as e:
        logger.error(f"Loading to MinIO failed: {e}")
        raise


def monitor_pipeline():
    """Monitor pipeline execution and generate metrics"""
    try:
        logger.info("Monitoring pipeline")
        
        # This would integrate with Prometheus/Grafana
        # For now, just log completion
        logger.info("Pipeline monitoring completed")
        return True
    except Exception as e:
        logger.error(f"Monitoring failed: {e}")
        raise


# Define tasks
task_extract_web = PythonOperator(
    task_id="extract_web_data",
    python_callable=extract_web_data,
    dag=dag,
)

task_extract_csv = PythonOperator(
    task_id="extract_csv_data",
    python_callable=extract_csv_data,
    dag=dag,
)

task_extract_db = PythonOperator(
    task_id="extract_database_data",
    python_callable=extract_database_data,
    dag=dag,
)

task_transform = PythonOperator(
    task_id="transform_data",
    python_callable=transform_data,
    dag=dag,
)

task_load = PythonOperator(
    task_id="load_to_minio",
    python_callable=load_to_minio,
    dag=dag,
)

task_monitor = PythonOperator(
    task_id="monitor_pipeline",
    python_callable=monitor_pipeline,
    dag=dag,
)

# Set task dependencies
# Extraction tasks run in parallel
[task_extract_web, task_extract_csv, task_extract_db] >> task_transform >> task_load >> task_monitor
