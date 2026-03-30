"""Main ETL Pipeline Entry Point"""

import logging
import os
from pathlib import Path
from dotenv import load_dotenv
import yaml

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def load_config(config_file: str) -> dict:
    """Load configuration from YAML file"""
    try:
        with open(config_file, "r") as f:
            config = yaml.safe_load(f)
        logger.info(f"Loaded config from {config_file}")
        return config
    except FileNotFoundError:
        logger.warning(f"Config file not found: {config_file}")
        return {}


def main():
    """Main entry point"""
    logger.info("🚀 Starting ETL Pipeline")
    
    # Load configurations
    spark_config = load_config("config/spark_config.yaml")
    logging_config = load_config("config/logging_config.yaml")
    airflow_config = load_config("config/airflow_config.yaml")
    
    logger.info("✅ Pipeline initialized and ready to run")
    logger.info("📊 Airflow Dashboard: http://localhost:8080")
    logger.info("📦 MinIO Console: http://localhost:9001")
    logger.info("⚙️ Spark Master: http://localhost:8080")


if __name__ == "__main__":
    main()
