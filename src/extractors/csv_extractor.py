"""CSV file extractor"""

import logging
from typing import List, Dict, Any
import pandas as pd
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class CSVExtractor:
    """Extract data from CSV files"""

    def __init__(self, encoding: str = "utf-8"):
        """
        Initialize CSV extractor.
        
        Args:
            encoding: File encoding
        """
        self.encoding = encoding

    def extract(self, filepath: str, **kwargs) -> List[Dict[str, Any]]:
        """
        Extract data from CSV file.
        
        Args:
            filepath: Path to CSV file
            **kwargs: Additional pandas read_csv arguments
            
        Returns:
            List of dictionaries (one per row)
        """
        try:
            logger.info(f"Extracting CSV from {filepath}")
            
            # Read CSV with pandas
            df = pd.read_csv(filepath, encoding=self.encoding, **kwargs)
            
            # Add metadata
            df["extracted_at"] = datetime.utcnow().isoformat()
            df["source_file"] = Path(filepath).name
            df["source"] = "csv"
            
            # Convert to list of dicts
            records = df.to_dict("records")
            
            logger.info(f"Extracted {len(records)} records from {filepath}")
            return records
            
        except FileNotFoundError:
            logger.error(f"CSV file not found: {filepath}")
            raise
        except Exception as e:
            logger.error(f"Error extracting CSV: {e}")
            raise

    def extract_multiple(self, directory: str, pattern: str = "*.csv") -> Dict[str, List]:
        """
        Extract from multiple CSV files in a directory.
        
        Args:
            directory: Directory containing CSV files
            pattern: File pattern (default: *.csv)
            
        Returns:
            Dictionary with filename as key and records as value
        """
        results = {}
        dir_path = Path(directory)
        
        if not dir_path.exists():
            logger.error(f"Directory not found: {directory}")
            raise FileNotFoundError(f"Directory not found: {directory}")
        
        for filepath in dir_path.glob(pattern):
            logger.info(f"Processing {filepath.name}")
            try:
                results[filepath.name] = self.extract(str(filepath))
            except Exception as e:
                logger.warning(f"Skipped {filepath.name}: {e}")
                continue
        
        return results


if __name__ == "__main__":
    # Testing
    logging.basicConfig(level=logging.INFO)
    extractor = CSVExtractor()
    
    # Example: Extract from a specific CSV
    # records = extractor.extract("data/sample.csv")
    # print(f"Extracted {len(records)} records")
