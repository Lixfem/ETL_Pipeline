# Architecture du Pipeline ETL

## Vue d'ensemble

Le pipeline ETL Industrialisé suit l'architecture moderne d'un data lakehouse avec les composants suivants:

```
┌─────────────────────────────────────────────────────────────────┐
│                      DONNÉES SOURCES                             │
├─────────────────────────────────────────────────────────────────┤
│  📄 Web (books.toscrape.com)  │  📊 CSV  │  🗄️ Database (SQL)   │
└────────────┬────────────────────────────┬──────────────────┬────┘
             │                            │                  │
             └────────────────┬───────────┴──────────────────┘
                              │
                    ┌─────────▼────────┐
                    │   EXTRACTORS     │
                    │ (Parallel Jobs)  │
                    └─────────┬────────┘
                              │
              ┌───────────────▼──────────────────┐
              │    DATA VALIDATION & QUALITY    │
              └───────────────┬──────────────────┘
                              │
              ┌───────────────▼──────────────────┐
              │  TRANSFORMATIONS (APACHE SPARK) │
              │  - Nettoyage                    │
              │  - Dédoublonnage                │
              │  - Enrichissement               │
              │  - Partitionnement              │
              └───────────────┬──────────────────┘
                              │
              ┌───────────────▼──────────────────┐
              │   CHARGEMENT (MinIO S3)          │
              │   - Format: Parquet/CSV/JSON    │
              │   - Partitioning: Year/Month/Day │
              └───────────────┬──────────────────┘
                              │
              ┌───────────────▼──────────────────┐
              │   DATA LAKEHOUSE (MinIO)         │
              └───────────────┬──────────────────┘
                              │
        ┌─────────────────────┼──────────────────┐
        │                     │                  │
    ┌───▼────┐          ┌─────▼──┐        ┌──────▼─────┐
    │Analytics│        │ Reports │      │Dashboards  │
    └────────┘          └────────┘        └────────────┘
```

## Composants Principaux

### 1. **Extracteurs (src/extractors/)**

#### WebExtractor
- **Source**: https://books.toscrape.com/
- **Technologie**: BeautifulSoup 4
- **Fréquence**: Configurable (daily par défaut)
- **Données extraites**: Titre, prix, évaluation, disponibilité

#### CSVExtractor
- **Sources**: Fichiers CSV locaux ou cloud
- **Technologie**: Pandas
- **Formats supportés**: CSV, TSV, délimiteurs personnalisés
- **Métadonnées**: Nom fichier, date extraction

#### DatabaseExtractor
- **Sources**: PostgreSQL, MySQL, Oracle, SQL Server
- **Technologie**: SQLAlchemy + Pandas
- **Modes**: Requête directe ou extraction table
- **Chargement**: Requêtes optimisées avec partitions

### 2. **Transformateurs (src/transformers/)**

Le module `DataTransformer` effectue:

```python
Données brutes
    ↓
Nettoyage (trim, null handling)
    ↓
Déduplication (par clé ou tous les champs)
    ↓
Normalisation de texte
    ↓
Ajout de colonnes de partitionnement
    ↓
Validation de schéma
    ↓
Données transformées
```

**Transformations appliquées:**
- Suppression des espaces blancs
- Gestion des valeurs NULL
- Suppression des doublons
- Normalisation (lowercase, regex)
- Ajout de métadonnées (year, month, day)
- Timestamps de traitement

### 3. **Chargateurs (src/loaders/)**

Le `MinIOLoader` gère:
- Création de buckets automatique
- Upload de fichiers
- Formats: Parquet, CSV, JSON
- Partitionnement par date
- Gestion des erreurs et retries

### 4. **Orchestration (Airflow)**

**DAG Principal**: `etl_pipeline_dag.py`

```
Extraction (3 tâches parallèles)
    ↓
Transformation (1 tâche séquentielle)
    ↓
Chargement (1 tâche séquentielle)
    ↓
Monitoring (1 tâche de validation)
```

**Caractéristiques:**
- Retry automatique (2 tentatives)
- Délai entre retries: 5 minutes
- Exécution quotidienne
- Gestion des erreurs par tâche
- Logs détaillés

### 5. **Stockage (MinIO)**

Structure des données:

```
etl-data/
├── books/
│   ├── raw/
│   │   └── YYYY/MM/DD/books.json
│   └── transformed/
│       └── YYYY/MM/DD/books.parquet
├── csv/
│   ├── raw/
│   └── processed/
└── database/
    ├── table_name/
    └── incremental/
```

## Flow de Données

### Intégration Spark

```python
# Spark Cluster Configuration
Master: spark://localhost:7077
Worker: spark://localhost:7078
Driver Memory: 1GB
Executor Memory: 2GB x 2 instances
```

### Partitioning Strategy

```sql
-- Données partitionnées par date
PARTITION BY YEAR, MONTH, DAY

-- Bénéfices:
-- 1. Lectures optimisées (pruning)
-- 2. Parallélisation distribuée
-- 3. Rétention basée sur date
-- 4. Performance des requêtes
```

## Configuration et Sécurité

### Variables d'Environnement

```bash
# Authentification
MINIO_ROOT_USER=<username>
MINIO_ROOT_PASSWORD=<secure_password>

# Connectivité
MINIO_ENDPOINT=minio:9000
DB_HOST=postgres
SPARK_MASTER=spark://spark-master:7077

# Logging
LOG_LEVEL=INFO
DEBUG=false
```

### Secrets Managment

- Les credentials sont stockés dans `.env`
- Le fichier `.env` est dans `.gitignore`
- Utilisation des variables d'environnement en runtime
- Audit logging pour les opérations sensibles

## Performance et Qualité

### Métriques Surveillées

```
- Temps total d'exécution du pipeline
- Nombre de lignes extraites/transformées/chargées
- Taux d'erreurs par étape
- Utilisation mémoire Spark
- Taille des données en MinIO
```

### Critères de Qualité

```python
# Data Quality Checks
✓ Contrôle des nulls
✓ Vérification des schémas
✓ Détection des doublons
✓ Validation des types
✓ Intégrité référentielle (si applicable)
```

## Dépannage

### Log Files

```
logs/
├── etl_pipeline.log      # Logs généraux
├── etl_error.log         # Erreurs uniquement
└── spark/                # Logs Spark
```

### Monitoring

- Airflow UI: http://localhost:8080
- Spark UI: http://localhost:8080
- MinIO Console: http://localhost:9001

## Prochaines Étapes

1. Ajouter d'autres sources de données
2. Implémenter des transformations métier complexes
3. Intégrer avec des outils BI (Power BI, Tableau)
4. Mettre en place des alertes Slack/Email
5. Conteneurisation pour production

