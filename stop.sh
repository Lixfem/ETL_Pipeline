#!/bin/bash
# Stop and cleanup ETL Pipeline

echo "🛑 Stopping ETL Pipeline..."

docker-compose -f docker/docker-compose.yml down

echo "✅ Pipeline stopped"
echo "ℹ️  Data is preserved in volumes (use -v flag to remove volumes)"
