@echo off
REM ETL Pipeline Deployment Script for Windows

echo 🚀 Starting ETL Pipeline Deployment...

REM Check if docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed
    exit /b 1
)

echo ✅ Docker is installed

REM Build Docker images
echo 🔨 Building Docker images...
docker-compose -f docker\docker-compose.yml build

REM Start services
echo 🚀 Starting services...
docker-compose -f docker\docker-compose.yml up -d

REM Wait for services
echo ⏳ Waiting for services to be healthy...
timeout /t 30

echo ✅ Deployment complete!
echo.
echo 📊 Access Points:
echo   - Airflow: http://localhost:8080
echo   - MinIO Console: http://localhost:9001
echo   - PostgreSQL: localhost:5432
echo.
