"""Tests for loaders"""

import pytest
from unittest.mock import Mock, patch, MagicMock


class TestMinIOLoader:
    """Test MinIO loader"""

    @pytest.fixture
    def mock_minio(self):
        """Create mock MinIO client"""
        with patch("src.loaders.minio_loader.Minio") as mock:
            yield mock

    @pytest.fixture
    def loader(self, mock_minio):
        """Create loader with mocked Minio"""
        from src.loaders.minio_loader import MinIOLoader
        
        return MinIOLoader(
            endpoint="localhost:9000",
            access_key="test",
            secret_key="test"
        )

    def test_init_minio(self, mock_minio):
        """Test MinIO initialization"""
        from src.loaders.minio_loader import MinIOLoader
        
        loader = MinIOLoader(
            endpoint="localhost:9000",
            access_key="test",
            secret_key="test"
        )
        
        assert loader.client is not None

    def test_create_bucket_if_not_exists(self, loader, mock_minio):
        """Test bucket creation"""
        # Mock bucket_exists to return False
        loader.client.bucket_exists = Mock(return_value=False)
        loader.client.make_bucket = Mock()
        
        result = loader.create_bucket_if_not_exists("test-bucket")
        
        assert result is True
        loader.client.make_bucket.assert_called_once()

    def test_list_objects(self, loader):
        """Test listing objects"""
        # Mock list_objects
        mock_obj1 = Mock()
        mock_obj1.object_name = "file1.txt"
        mock_obj2 = Mock()
        mock_obj2.object_name = "file2.txt"
        
        loader.client.list_objects = Mock(return_value=[mock_obj1, mock_obj2])
        
        objects = loader.list_objects("test-bucket")
        
        assert len(objects) == 2
        assert objects[0] == "file1.txt"

    @pytest.mark.skip(reason="Requires actual MinIO instance")
    def test_upload_dataframe_integration(self, loader):
        """Integration test for uploading DataFrame"""
        # This would require actual MinIO running
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
