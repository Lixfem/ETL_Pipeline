#!/bin/bash
# ETL Pipeline Deployment Script

set -e

echo "🚀 Starting ETL Pipeline Deployment..."

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed"
    exit 1
fi

echo "✅ Prerequisites met"

# Build Docker images
echo "🔨 Building Docker images..."
docker-compose -f docker/docker-compose.yml build

# Start services
echo "🚀 Starting services..."
docker-compose -f docker/docker-compose.yml up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 30

# Initialize Airflow
echo "⚙️ Initializing Airflow..."
docker-compose -f docker/docker-compose.yml exec -T airflow airflow db init

# Create default Airflow user
echo "👤 Creating Airflow user..."
docker-compose -f docker/docker-compose.yml exec -T airflow airflow users create \
    --username admin \
    --password admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com

# Initialize MinIO bucket
echo "📦 Initializing MinIO buckets..."
docker-compose -f docker/docker-compose.yml exec -T minio mc alias set minio http://localhost:9000 minioadmin minioadmin123 || true
docker-compose -f docker/docker-compose.yml exec -T minio mc mb minio/etl-data || true

echo "✅ Deployment complete!"
echo ""
echo "📊 Access Points:"
echo "  - Airflow: http://localhost:8080 (admin/admin)"
echo "  - Spark: http://localhost:8080"
echo "  - MinIO Console: http://localhost:9001 (minioadmin/minioadmin123)"
echo "  - PostgreSQL: localhost:5432"
echo ""
