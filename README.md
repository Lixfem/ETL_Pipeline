# Pipeline ETL Industrialisé

Un pipeline ETL (Extract, Transform, Load) complet et automatisé pour ingérer, transformer et stocker des données depuis multiples sources.

## 📋 Aperçu du Projet

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      DATA SOURCES                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                   │
│  │ Web Scrap│ │ CSV Files│ │ Database │                   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘                   │
└───────┼─────────────┼─────────────┼──────────────────────────┘
        │             │             │
        └─────────────┴─────────────┘
                │
        ┌───────▼────────┐
        │   EXTRACTORS   │
        └───────┬────────┘
                │
        ┌───────▼────────────────┐
        │  TRANSFORMERS (SPARK)  │
        └───────┬────────────────┘
                │
        ┌───────▼────────┐
        │    LOADERS     │
        └───────┬────────┘
                │
        ┌───────▼────────┐
        │     MinIO      │
        └────────────────┘
                │
        ┌───────▼────────────────┐
        │ ORCHESTRATION (AIRFLOW)│
        └────────────────────────┘
```

### Caractéristiques

✅ Extraction depuis 3+ sources (Web, CSV, SQL)  
✅ Transformation distribuée avec Apache Spark  
✅ Orchestration automatisée avec Airflow  
✅ Stockage objet (MinIO S3-compatible)  
✅ Tests unitaires avec couverture >80%  
✅ Conteneurisation Docker/Compose  
✅ Logging structuré et monitoring  
✅ Configuration externalisée et sécurisée  

## 🚀 Démarrage Rapide

### Prérequis

- Python 3.10+
- Docker & Docker Compose
- Java 11+ (pour Spark)
- Git

### Installation

```bash
# Cloner le projet
git clone <repo_url>
cd ETL_Pipeline

# Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
```

### Lancer avec Docker Compose

```bash
docker-compose up -d
```

Accédez à:
- **Airflow**: http://localhost:8080
- **MinIO Console**: http://localhost:9001
- **Spark UI**: http://localhost:4040

## 📁 Structure du Projet

```
ETL_Pipeline/
├── src/
│   ├── extractors/          # Modules d'extraction
│   │   ├── web_extractor.py
│   │   ├── csv_extractor.py
│   │   └── db_extractor.py
│   ├── transformers/        # Jobs Spark
│   │   ├── data_cleaner.py
│   │   └── data_aggregator.py
│   └── loaders/             # Chargement MinIO
│       └── minio_loader.py
├── dags/                    # DAGs Airflow
│   └── etl_dag.py
├── tests/                   # Tests unitaires
│   ├── test_extractors.py
│   ├── test_transformers.py
│   └── test_loaders.py
├── config/                  # Configuration
│   ├── logging_config.yaml
│   └── spark_config.yaml
├── docker/                  # Dockerfiles
│   ├── Dockerfile
│   └── docker-compose.yml
├── .env.example             # Variables d'environnement
├── requirements.txt         # Dépendances Python
└── README.md               # Cette documentation
```

## 🔧 Configuration

### Variables d'Environnement

Créez un fichier `.env`:

```bash
# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin123
MINIO_ENDPOINT=http://localhost:9000

# Database
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=password
DB_NAME=etl_db

# Airflow
AIRFLOW_HOME=/home/airflow/airflow
AIRFLOW__CORE__FERNET_KEY=generated_key
```

## 🧪 Tests

```bash
# Lancer tous les tests
pytest

# Avec couverture
pytest --cov=src tests/

# Rapport HTML
pytest --cov=src --cov-report=html tests/
```

## 📊 Monitoring

- **Logs**: `logs/` avec rotation quotidienne
- **Metrics**: Prometheus sur `:9090`
- **Airflow**: Tableau de bord sur `:8080`

## 🔐 Sécurité

- Secrets gérés via fichiers `.env` (ne pas committer)
- Credentials stockés en variables d'environnement
- Audit logging pour les opérations sensibles

## 📝 Documentation

- [Architecture Détaillée](docs/ARCHITECTURE.md)
- [Guide d'Installation](docs/INSTALLATION.md)
- [Guide de Déploiement](docs/DEPLOYMENT.md)

## 📄 Licence

Projet éducatif - Africa Tech Up 2025-2026
