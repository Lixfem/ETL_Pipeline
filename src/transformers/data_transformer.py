"""Spark data transformations"""

import logging
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import (
    col, trim, lower, regexp_replace, coalesce, 
    current_timestamp, year, month, day
)
from typing import List, Optional

logger = logging.getLogger(__name__)


class DataTransformer:
    """Transform data using Apache Spark"""

    def __init__(self, app_name: str = "ETL-Transformer"):
        """Initialize Spark session"""
        self.spark = SparkSession.builder \
            .appName(app_name) \
            .getOrCreate()
        logger.info("Spark session initialized")

    def create_dataframe(self, data: List[dict]) -> DataFrame:
        """
        Create Spark DataFrame from list of dictionaries.
        
        Args:
            data: List of dictionaries
            
        Returns:
            Spark DataFrame
        """
        try:
            df = self.spark.createDataFrame(data)
            logger.info(f"Created DataFrame with {df.count()} rows")
            return df
        except Exception as e:
            logger.error(f"Error creating DataFrame: {e}")
            raise

    def clean_data(self, df: DataFrame) -> DataFrame:
        """
        Clean data: remove nulls, trim strings, lowercase text.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        try:
            logger.info("Starting data cleaning")
            
            # Select all columns and apply transformations
            for col_name in df.columns:
                col_type = df.schema[col_name].dataType
                
                # Trim strings
                if "string" in str(col_type):
                    df = df.withColumn(col_name, trim(col(col_name)))
            
            # Add processing timestamp
            df = df.withColumn("processed_at", current_timestamp())
            
            logger.info("Data cleaning completed")
            return df
            
        except Exception as e:
            logger.error(f"Error cleaning data: {e}")
            raise

    def deduplicate(self, df: DataFrame, subset: Optional[List[str]] = None) -> DataFrame:
        """
        Remove duplicate rows.
        
        Args:
            df: Input DataFrame
            subset: Columns to consider for duplicates (None = all columns)
            
        Returns:
            DataFrame without duplicates
        """
        try:
            if subset:
                df = df.dropDuplicates(subset)
                logger.info(f"Removed duplicates based on {subset}")
            else:
                count_before = df.count()
                df = df.dropDuplicates()
                count_after = df.count()
                logger.info(f"Removed duplicates: {count_before - count_after} rows")
            
            return df
        except Exception as e:
            logger.error(f"Error deduplicating: {e}")
            raise

    def normalize_text(self, df: DataFrame, columns: List[str]) -> DataFrame:
        """
        Normalize text columns: trim, lowercase, remove special chars.
        
        Args:
            df: Input DataFrame
            columns: Column names to normalize
            
        Returns:
            DataFrame with normalized columns
        """
        try:
            logger.info(f"Normalizing text columns: {columns}")
            
            for col_name in columns:
                df = df.withColumn(
                    col_name,
                    lower(trim(regexp_replace(col(col_name), "[^a-zA-Z0-9\\s]", "")))
                )
            
            return df
        except Exception as e:
            logger.error(f"Error normalizing text: {e}")
            raise

    def add_partitions(self, df: DataFrame, partition_cols: List[str]) -> DataFrame:
        """
        Add partition columns for better data organization.
        
        Args:
            df: Input DataFrame
            partition_cols: Columns to add (e.g., ["year", "month"])
            
        Returns:
            DataFrame with partition columns
        """
        try:
            logger.info(f"Adding partition columns: {partition_cols}")
            
            if "year" in partition_cols and "extracted_at" in df.columns:
                df = df.withColumn("year", year(col("extracted_at")))
            
            if "month" in partition_cols and "extracted_at" in df.columns:
                df = df.withColumn("month", month(col("extracted_at")))
            
            if "day" in partition_cols and "extracted_at" in df.columns:
                df = df.withColumn("day", day(col("extracted_at")))
            
            return df
        except Exception as e:
            logger.error(f"Error adding partitions: {e}")
            raise

    def get_stats(self, df: DataFrame) -> dict:
        """Get DataFrame statistics"""
        try:
            stats = {
                "row_count": df.count(),
                "column_count": len(df.columns),
                "columns": df.columns,
                "schema": df.schema
            }
            logger.info(f"DataFrame stats: {stats['row_count']} rows, {stats['column_count']} columns")
            return stats
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            raise

    def stop(self):
        """Stop Spark session"""
        self.spark.stop()
        logger.info("Spark session stopped")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Testing
    transformer = DataTransformer()
    
    # Example data
    sample_data = [
        {"name": "  John  ", "age": 30, "city": "NYC"},
        {"name": "Jane", "age": 25, "city": "LA"},
    ]
    
    df = transformer.create_dataframe(sample_data)
    df = transformer.clean_data(df)
    df.show()
    
    transformer.stop()
