"""Tests for transformers"""

import pytest
from src.transformers.data_transformer import DataTransformer


class TestDataTransformer:
    """Test data transformer"""

    @pytest.fixture
    def transformer(self):
        """Create transformer instance"""
        return DataTransformer()

    @pytest.fixture
    def sample_data(self):
        """Create sample data"""
        return [
            {"name": "  John  ", "age": 30, "city": "NYC"},
            {"name": "Jane", "age": 25, "city": "LA"},
            {"name": "  Bob  ", "age": 35, "city": "NYC"},
        ]

    def test_create_dataframe(self, transformer, sample_data):
        """Test creating DataFrame from data"""
        df = transformer.create_dataframe(sample_data)
        
        assert df.count() == 3
        assert len(df.columns) >= 3

    def test_clean_data(self, transformer, sample_data):
        """Test data cleaning"""
        df = transformer.create_dataframe(sample_data)
        df_clean = transformer.clean_data(df)
        
        # Check that processed_at column was added
        assert "processed_at" in df_clean.columns

    def test_deduplicate(self, transformer, sample_data):
        """Test deduplication"""
        # Add duplicate
        sample_data.append({"name": "John", "age": 30, "city": "NYC"})
        
        df = transformer.create_dataframe(sample_data)
        df_dedup = transformer.deduplicate(df)
        
        # Should have removed duplicate
        assert df_dedup.count() < df.count()

    def test_add_partitions(self, transformer, sample_data):
        """Test adding partition columns"""
        df = transformer.create_dataframe(sample_data)
        df = transformer.clean_data(df)
        df_part = transformer.add_partitions(df, ["year", "month"])
        
        assert "year" in df_part.columns
        assert "month" in df_part.columns

    def test_get_stats(self, transformer, sample_data):
        """Test getting DataFrame statistics"""
        df = transformer.create_dataframe(sample_data)
        stats = transformer.get_stats(df)
        
        assert stats["row_count"] == 3
        assert stats["column_count"] >= 3
        assert "columns" in stats

    def teardown_method(self):
        """Clean up Spark sessions"""
        # Spark sessions are cleaned up automatically
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
