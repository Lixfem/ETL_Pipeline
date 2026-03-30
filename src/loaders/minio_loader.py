"""MinIO storage loader"""

import logging
from typing import Optional
from minio import Minio
from minio.error import S3Error
from datetime import datetime
import json
import io

logger = logging.getLogger(__name__)


class MinIOLoader:
    """Load data to MinIO S3-compatible storage"""

    def __init__(self, endpoint: str, access_key: str, secret_key: str,
                 secure: bool = False, region: str = "us-east-1"):
        """
        Initialize MinIO client.
        
        Args:
            endpoint: MinIO endpoint (e.g., localhost:9000)
            access_key: Access key
            secret_key: Secret key
            secure: Use HTTPS
            region: AWS region
        """
        try:
            self.client = Minio(
                endpoint,
                access_key=access_key,
                secret_key=secret_key,
                secure=secure,
                region=region
            )
            logger.info(f"Connected to MinIO at {endpoint}")
        except Exception as e:
            logger.error(f"Failed to initialize MinIO client: {e}")
            raise

    def create_bucket_if_not_exists(self, bucket_name: str) -> bool:
        """
        Create bucket if it doesn't exist.
        
        Args:
            bucket_name: Name of the bucket
            
        Returns:
            True if bucket was created or exists
        """
        try:
            if not self.client.bucket_exists(bucket_name):
                self.client.make_bucket(bucket_name)
                logger.info(f"Created bucket: {bucket_name}")
            else:
                logger.info(f"Bucket already exists: {bucket_name}")
            return True
        except S3Error as e:
            logger.error(f"Error creating bucket: {e}")
            raise

    def upload_dataframe(self, df, bucket_name: str, object_name: str,
                        format: str = "parquet", partition_cols: Optional[list] = None) -> bool:
        """
        Upload Spark DataFrame to MinIO.
        
        Args:
            df: Spark DataFrame
            bucket_name: Target bucket
            object_name: Path in bucket (without extension)
            format: File format (parquet, csv, json)
            partition_cols: Columns to partition by
            
        Returns:
            True if successful
        """
        try:
            # Ensure bucket exists
            self.create_bucket_if_not_exists(bucket_name)
            
            logger.info(f"Uploading DataFrame to {bucket_name}/{object_name}")
            
            # Determine file extension
            ext = f".{format}"
            full_path = f"{object_name}{ext}" if not object_name.endswith(ext) else object_name
            
            # For partitioned writes, we need to handle differently
            if partition_cols:
                # Write to temp location and then upload
                logger.info(f"Writing partitioned data by {partition_cols}")
                # This would be handled at a lower level with Delta Lake or similar
                # For now, log the intent
                logger.warning("Partitioned writes require Delta Lake integration")
            
            # Convert DataFrame to bytes
            if format == "parquet":
                # Using to_parquet would require writing to disk first
                # For now, use JSON as intermediate
                json_str = df.toPandas().to_json(orient="records")
                data = json_str.encode("utf-8")
                content_type = "application/json"
            elif format == "csv":
                csv_str = df.toPandas().to_csv(index=False)
                data = csv_str.encode("utf-8")
                content_type = "text/csv"
            else:  # json
                json_str = df.toPandas().to_json(orient="records")
                data = json_str.encode("utf-8")
                content_type = "application/json"
            
            # Upload to MinIO
            self.client.put_object(
                bucket_name,
                full_path,
                io.BytesIO(data),
                len(data),
                content_type=content_type
            )
            
            logger.info(f"Successfully uploaded to {bucket_name}/{full_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error uploading DataFrame: {e}")
            raise

    def upload_file(self, local_path: str, bucket_name: str, 
                   object_name: str, content_type: str = "application/octet-stream") -> bool:
        """
        Upload local file to MinIO.
        
        Args:
            local_path: Local file path
            bucket_name: Target bucket
            object_name: Path in bucket
            content_type: MIME type
            
        Returns:
            True if successful
        """
        try:
            self.create_bucket_if_not_exists(bucket_name)
            
            logger.info(f"Uploading {local_path} to {bucket_name}/{object_name}")
            
            self.client.fput_object(
                bucket_name,
                object_name,
                local_path,
                content_type=content_type
            )
            
            logger.info(f"Successfully uploaded {local_path}")
            return True
            
        except S3Error as e:
            logger.error(f"Error uploading file: {e}")
            raise

    def download_file(self, bucket_name: str, object_name: str, 
                     local_path: str) -> bool:
        """
        Download file from MinIO.
        
        Args:
            bucket_name: Source bucket
            object_name: Object path in bucket
            local_path: Local destination
            
        Returns:
            True if successful
        """
        try:
            logger.info(f"Downloading {bucket_name}/{object_name} to {local_path}")
            
            self.client.fget_object(bucket_name, object_name, local_path)
            
            logger.info(f"Successfully downloaded to {local_path}")
            return True
            
        except S3Error as e:
            logger.error(f"Error downloading file: {e}")
            raise

    def list_objects(self, bucket_name: str, prefix: str = "") -> list:
        """
        List objects in bucket.
        
        Args:
            bucket_name: Bucket name
            prefix: Object prefix filter
            
        Returns:
            List of object names
        """
        try:
            objects = []
            for obj in self.client.list_objects(bucket_name, prefix=prefix):
                objects.append(obj.object_name)
            
            logger.info(f"Found {len(objects)} objects in {bucket_name}/{prefix}")
            return objects
            
        except S3Error as e:
            logger.error(f"Error listing objects: {e}")
            raise

    def delete_object(self, bucket_name: str, object_name: str) -> bool:
        """
        Delete object from MinIO.
        
        Args:
            bucket_name: Bucket name
            object_name: Object path
            
        Returns:
            True if successful
        """
        try:
            self.client.remove_object(bucket_name, object_name)
            logger.info(f"Deleted {bucket_name}/{object_name}")
            return True
        except S3Error as e:
            logger.error(f"Error deleting object: {e}")
            raise


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Testing
    # loader = MinIOLoader("localhost:9000", "minioadmin", "minioadmin123")
    # loader.create_bucket_if_not_exists("test-bucket")
    # objects = loader.list_objects("test-bucket")
