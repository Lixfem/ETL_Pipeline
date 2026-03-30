"""Test configuration"""

import pytest
import logging

# Configure logging for tests
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


@pytest.fixture(scope="session")
def test_config():
    """Provide test configuration"""
    return {
        "test_data_dir": "/tmp/test_data",
        "minio_endpoint": "localhost:9000",
        "minio_bucket": "test-bucket",
    }
