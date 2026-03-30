"""Database extractor for SQL sources"""

import logging
from typing import List, Dict, Any, Optional
from sqlalchemy import create_engine, inspect
from sqlalchemy.pool import QueuePool
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)


class DatabaseExtractor:
    """Extract data from SQL databases"""

    def __init__(self, connection_string: str):
        """
        Initialize database extractor.
        
        Args:
            connection_string: SQLAlchemy connection string
                Example: postgresql://user:password@localhost:5432/dbname
        """
        self.connection_string = connection_string
        self.engine = None
        self._init_engine()

    def _init_engine(self):
        """Initialize database engine"""
        try:
            logger.info("Initializing database connection")
            self.engine = create_engine(
                self.connection_string,
                poolclass=QueuePool,
                pool_size=5,
                max_overflow=10
            )
            # Test connection
            with self.engine.connect() as conn:
                conn.execute("SELECT 1")
            logger.info("Database connection established")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    def extract_table(self, table_name: str, 
                     where_clause: Optional[str] = None,
                     limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Extract data from a specific table.
        
        Args:
            table_name: Name of the table
            where_clause: SQL WHERE clause (without WHERE keyword)
            limit: Maximum number of rows to extract
            
        Returns:
            List of dictionaries
        """
        try:
            logger.info(f"Extracting from table: {table_name}")
            
            query = f"SELECT * FROM {table_name}"
            
            if where_clause:
                query += f" WHERE {where_clause}"
            
            if limit:
                query += f" LIMIT {limit}"
            
            df = pd.read_sql(query, self.engine)
            
            # Add metadata
            df["extracted_at"] = datetime.utcnow().isoformat()
            df["source_table"] = table_name
            df["source"] = "database"
            
            records = df.to_dict("records")
            logger.info(f"Extracted {len(records)} records from {table_name}")
            return records
            
        except Exception as e:
            logger.error(f"Error extracting from {table_name}: {e}")
            raise

    def extract_query(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute custom SQL query and return results.
        
        Args:
            query: SQL query string
            
        Returns:
            List of dictionaries
        """
        try:
            logger.info("Executing custom query")
            df = pd.read_sql(query, self.engine)
            
            df["extracted_at"] = datetime.utcnow().isoformat()
            df["source"] = "database_custom_query"
            
            records = df.to_dict("records")
            logger.info(f"Query returned {len(records)} records")
            return records
            
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise

    def get_tables(self) -> List[str]:
        """Get list of all tables in database"""
        try:
            inspector = inspect(self.engine)
            tables = inspector.get_table_names()
            logger.info(f"Found {len(tables)} tables")
            return tables
        except Exception as e:
            logger.error(f"Error getting tables: {e}")
            raise

    def close(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()
            logger.info("Database connection closed")


if __name__ == "__main__":
    # Testing
    logging.basicConfig(level=logging.INFO)
    
    # Example connection string (PostgreSQL)
    # conn_str = "postgresql://user:password@localhost:5432/mydb"
    # extractor = DatabaseExtractor(conn_str)
    # tables = extractor.get_tables()
    # records = extractor.extract_table("my_table", limit=100)
