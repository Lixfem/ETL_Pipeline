# Quick Start Guide - Démarrage Rapide

## Pour les Pressés (5 minutes) 🚀

### Option 1: Docker (Recommandé)

```bash
# 1. Clone et configuration
git clone <repo_url>
cd ETL_Pipeline
cp .env.example .env

# 2. Lancer tout en un clic
./deploy.sh           # macOS/Linux
# OU
.\deploy.bat          # Windows PowerShell

# 3. Attendre 2-3 minutes
# ✅ Airflow: http://localhost:8080
# ✅ MinIO: http://localhost:9001

# Connexion Airflow
# Login: admin
# Pass: admin
```

### Option 2: Python Local (10 minutes)

```bash
# 1. Prérequis
python --version      # 3.10+

# 2. Clone et env
git clone <repo_url>
cd ETL_Pipeline
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate sur Windows

# 3. Install
pip install -r requirements.txt

# 4. Configure
cp .env.example .env

# 5. Test
pytest tests/ -v
python -m src.extractors.web_extractor
```

## Structure Basique

```
ETL_Pipeline/
├── src/
│   ├── extractors/     ← Récupérer données
│   ├── transformers/   ← Nettoyer/transformer
│   └── loaders/        ← Sauvegarder
├── dags/
│   └── etl_pipeline_dag.py  ← Orchestration
├── tests/              ← Tests
├── docker/             ← Conteneurisation
├── config/             ← Configuration
└── README.md
```

## Cas d'Usage Courants

### 🕷️ Scraper un site web

```python
from src.extractors.web_extractor import WebExtractor

extractor = WebExtractor()
books = extractor.scrape_books(max_pages=5)
print(f"Extracted {len(books)} books")
```

### 📊 Lire des CSV

```python
from src.extractors.csv_extractor import CSVExtractor

extractor = CSVExtractor()
records = extractor.extract("data/myfile.csv")
print(f"Extracted {len(records)} records")
```

### 🔄 Transformer avec Spark

```python
from src.transformers.data_transformer import DataTransformer

transformer = DataTransformer()
df = transformer.create_dataframe(records)
df = transformer.clean_data(df)
df = transformer.deduplicate(df)
df.show()
```

### 💾 Sauvegarder dans MinIO

```python
from src.loaders.minio_loader import MinIOLoader

loader = MinIOLoader("localhost:9000", "minioadmin", "minioadmin123")
loader.create_bucket_if_not_exists("my-bucket")
loader.upload_dataframe(df, "my-bucket", "data/transformed")
```

## Airflow Dashboard

### Première utilisation

1. **Accès**: http://localhost:8080
2. **Login**: admin / admin
3. **Voir le DAG**: etl_pipeline_main
4. **Trigger manuellement**: Bouton Play ▶️
5. **Voir les logs**: Cliquer sur une tâche → Logs

### Fonctionnalités

```
✓ Planification automatique (quotidienne)
✓ Retry automatique en cas d'erreur
✓ Visualisation du flux
✓ Historique d'exécution
✓ Monitoring en temps réel
```

## MinIO Console

### Accès

- **URL**: http://localhost:9001
- **Login**: minioadmin
- **Password**: minioadmin123

### Créer un bucket

```
1. Cliquer sur "Buckets"
2. Cliquer sur "Create Bucket"
3. Entrer "etl-data"
4. Créer
```

## Commandes Courantes

```bash
# Voir les logs
docker-compose logs -f

# Arrêter
docker-compose down

# Redémarrer
docker-compose restart

# Exécuter les tests
pytest tests/ -v

# Couverture des tests
pytest --cov=src tests/

# Nettoyer
docker-compose down -v  # ATTENTION: supprime les données!
```

## Dépannage Rapide

### ❌ Port déjà utilisé

```bash
# Port 8080 utilisé?
# Éditer docker-compose.yml:
# "8081:8080" au lieu de "8080:8080"
```

### ❌ Pas assez de mémoire

```bash
# Augmenter limite docker
# Dans docker-compose.yml, ajouter:
# deploy:
#   resources:
#     limits:
#       memory: 4G
```

### ❌ Conteneurs qui crashent

```bash
docker-compose logs airflow
docker-compose logs spark
docker-compose logs minio
```

## Prochaines Étapes

- [ ] 📖 Lire [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ ] 🔧 Lire [INSTALLATION.md](docs/INSTALLATION.md)
- [ ] 📦 Lire [DEPLOYMENT.md](docs/DEPLOYMENT.md)
- [ ] 🧪 Ajouter vos extractors personnalisés
- [ ] 🚀 Déployer en production

## Support et Ressources

- 📚 Documentation: Voir `docs/`
- 🧪 Exemples: Voir `tests/`
- 💬 Issues: GitHub Issues
- 📧 Contact: contact@africatechup.com

---

**Bon développement! 🎉**

Vous avez besoin d'aide? Consultez les guides complets dans le dossier `docs/`
