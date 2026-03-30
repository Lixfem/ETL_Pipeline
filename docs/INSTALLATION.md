# Guide d'Installation

## Prérequis Système

### Obligatoires

- **Python**: 3.10 ou supérieur
- **Docker**: 20.10 ou supérieur
- **Docker Compose**: 2.0 ou supérieur
- **Git**: 2.30 ou supérieur
- **RAM**: 8GB minimum (16GB recommandé)
- **Espace disque**: 20GB pour les données et conteneurs

### Windows

```powershell
# Installation via Chocolatey
choco install python docker docker-compose git

# Ou télécharger
# - Python: https://www.python.org/downloads/
# - Docker Desktop: https://www.docker.com/products/docker-desktop
# - Git: https://git-scm.com/download/win
```

### macOS

```bash
# Installation via Homebrew
brew install python@3.10 docker git
brew install --cask docker
```

### Linux (Ubuntu/Debian)

```bash
# Mise à jour
sudo apt-get update && sudo apt-get upgrade -y

# Installation
sudo apt-get install -y python3.10 python3.10-venv git
sudo apt-get install -y docker.io docker-compose
sudo usermod -aG docker ${USER}
```

## Installation Locale (Développement)

### 1. Cloner le projet

```bash
git clone <repository_url>
cd ETL_Pipeline
```

### 2. Créer l'environnement virtuel

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3.10 -m venv venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

```bash
# Copier le fichier d'exemple
cp .env.example .env

# Editer .env avec vos configurations
# IMPORTANT: Ne pas committer .env
```

### 5. Initialiser le projet

```bash
# Créer les répertoires nécessaires
mkdir -p logs data/csv data/database

# Vérifier l'installation
python -m src.extractors.web_extractor
```

## Installation avec Docker (Recommandé)

### 1. Préparation

```bash
cd ETL_Pipeline
cp .env.example .env
```

### 2. Déploiement

#### Windows PowerShell

```powershell
# Rendre le script exécutable et lancer
.\deploy.bat
```

#### macOS/Linux Bash

```bash
chmod +x deploy.sh
./deploy.sh
```

#### Ou manuellement

```bash
docker-compose -f docker/docker-compose.yml build
docker-compose -f docker/docker-compose.yml up -d
```

### 3. Vérification

```bash
# Vérifier que tous les services sont en cours d'exécution
docker-compose -f docker/docker-compose.yml ps

# Logs des services
docker-compose -f docker/docker-compose.yml logs -f

# Ou pour un service spécifique
docker-compose -f docker/docker-compose.yml logs -f airflow
```

## Configuration Post-Installation

### Airflow

1. **Accès**: http://localhost:8080
2. **Identifiants par défaut**: admin/admin
3. **Ajouter des connexions**:
   - Menu → Admin → Connections
   - Type: PostgreSQL
   - Host: postgres
   - Database: etl_db
   - User: postgres
   - Password: postgres

### MinIO

1. **Accès Console**: http://localhost:9001
2. **Identifiants**: minioadmin/minioadmin123
3. **Créer un bucket**:
   ```bash
   docker-compose exec minio mc alias set minio http://localhost:9000 minioadmin minioadmin123
   docker-compose exec minio mc mb minio/etl-data
   ```

### PostgreSQL

Connexion depuis CLI:

```bash
docker-compose exec postgres psql -U postgres -d etl_db
```

## Tests

### Exécuter les tests

```bash
# Installation des dépendances de test
pip install pytest pytest-cov pytest-mock

# Lancer tous les tests
pytest tests/

# Avec couverture
pytest --cov=src tests/

# Rapport HTML
pytest --cov=src --cov-report=html tests/
# Ouvrir htmlcov/index.html
```

### Tests spécifiques

```bash
# Tests des extractors
pytest tests/test_extractors.py -v

# Tests des transformers
pytest tests/test_transformers.py -v

# Tests des loaders
pytest tests/test_loaders.py -v
```

## Dépannage Installation

### Erreur: Port déjà utilisé

```bash
# Voir quels ports sont utilisés
netstat -ano  # Windows
lsof -i       # macOS/Linux

# Changer les ports dans docker-compose.yml
# Par exemple: "8081:8080" pour Airflow sur 8081
```

### Erreur: Docker ne démarre pas

```bash
# Redémarrer Docker
docker-compose down
docker-compose up -d

# Ou réinitialiser complètement
docker-compose down -v  # Attention: supprime les volumes!
docker system prune -a
```

### Manque de mémoire

```bash
# Augmenter la limite mémoire
# Éditer docker-compose.yml et ajouter sous chaque service:
# deploy:
#   resources:
#     limits:
#       memory: 2G
```

### Python: Module not found

```bash
# Vérifier l'activation de l'env virtuel
which python  # macOS/Linux
where python  # Windows

# Réinstaller les dépendances
pip install -r requirements.txt --force-reinstall
```

## Commandes Utiles

```bash
# Voir les logs en temps réel
docker-compose logs -f

# Arrêter tous les services
docker-compose down

# Supprimer tous les volumes (DANGER!)
docker-compose down -v

# Redémarrer un service
docker-compose restart airflow

# Exécuter une commande dans un conteneur
docker-compose exec airflow ls -la

# Accéder au shell d'un conteneur
docker-compose exec airflow bash
```

## Prochaines Étapes

1. ✅ Installation complète
2. 📝 Lire [ARCHITECTURE.md](ARCHITECTURE.md)
3. 🚀 Lire [DEPLOYMENT.md](DEPLOYMENT.md)
4. 📊 Accéder à Airflow UI
5. 🧪 Exécuter les tests

