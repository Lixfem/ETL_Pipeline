#!/bin/bash
# pytest configuration and test runner

echo "🧪 Running ETL Pipeline Tests..."

# Install test dependencies
pip install pytest pytest-cov pytest-mock

# Run tests with coverage
pytest --cov=src --cov-report=html --cov-report=term tests/

echo "✅ Tests completed"
echo "📊 Coverage report: htmlcov/index.html"
