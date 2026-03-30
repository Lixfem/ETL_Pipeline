"""Tests for extractors"""

import pytest
import json
import tempfile
from pathlib import Path
from src.extractors.csv_extractor import CSVExtractor


class TestCSVExtractor:
    """Test CSV extractor"""

    @pytest.fixture
    def csv_extractor(self):
        """Create extractor instance"""
        return CSVExtractor()

    @pytest.fixture
    def sample_csv_file(self):
        """Create sample CSV file"""
        import csv
        
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["name", "age", "city"])
            writer.writeheader()
            writer.writerow({"name": "John", "age": "30", "city": "NYC"})
            writer.writerow({"name": "Jane", "age": "25", "city": "LA"})
            return f.name

    def test_extract_csv(self, csv_extractor, sample_csv_file):
        """Test extracting CSV data"""
        records = csv_extractor.extract(sample_csv_file)
        
        assert len(records) == 2
        assert records[0]["name"] == "John"
        assert records[1]["age"] == 25

    def test_extract_csv_adds_metadata(self, csv_extractor, sample_csv_file):
        """Test that metadata is added to extracted records"""
        records = csv_extractor.extract(sample_csv_file)
        
        assert "extracted_at" in records[0]
        assert "source" in records[0]
        assert records[0]["source"] == "csv"

    def test_extract_nonexistent_file(self, csv_extractor):
        """Test error handling for non-existent file"""
        with pytest.raises(FileNotFoundError):
            csv_extractor.extract("/path/that/does/not/exist.csv")

    def teardown_method(self):
        """Clean up temporary files"""
        import glob
        for f in glob.glob("/tmp/tmp*.csv"):
            Path(f).unlink()


class TestWebExtractor:
    """Test web extractor"""

    @pytest.mark.skip(reason="Requires internet connection")
    def test_scrape_books(self):
        """Test scraping books from website"""
        from src.extractors.web_extractor import WebExtractor
        
        extractor = WebExtractor()
        books = extractor.scrape_books(max_pages=1)
        
        assert len(books) > 0
        assert "title" in books[0]
        assert "price" in books[0]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
