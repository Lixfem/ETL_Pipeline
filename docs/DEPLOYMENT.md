# Guide de Déploiement Production

## Checklist de Déploiement

### Phase 1: Préparation

- [ ] Code versionné sur Git avec tags de version
- [ ] Toutes les branches mergées dans main
- [ ] Tests passés (couverture >80%)
- [ ] Documentation à jour
- [ ] Variables d'environnement configurées
- [ ] Certificats SSL/TLS prêts

### Phase 2: Infrastructure

- [ ] Cluster Kubernetes configuré (optionnel)
- [ ] RabbitMQ/Redis pour Airflow (production)
- [ ] PostgreSQL avec backups (production)
- [ ] MinIO en mode haute disponibilité
- [ ] Monitoring/Alerting (Prometheus, Grafana)
- [ ] ELK Stack pour les logs

### Phase 3: Déploiement

- [ ] Image Docker testée
- [ ] Helm charts prêts (si K8s)
- [ ] Scripts de migration prêts
- [ ] Plan de rollback
- [ ] Notification aux stakeholders

## Déploiement sur Kubernetes

### 1. Préparation de l'image Docker

```bash
# Build image
docker build -f docker/Dockerfile -t etl-pipeline:1.0.0 .

# Push vers registry
docker tag etl-pipeline:1.0.0 registry.example.com/etl-pipeline:1.0.0
docker push registry.example.com/etl-pipeline:1.0.0
```

### 2. Création des manifests Kubernetes

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: etl-pipeline
  namespace: data
spec:
  replicas: 3
  selector:
    matchLabels:
      app: etl-pipeline
  template:
    metadata:
      labels:
        app: etl-pipeline
    spec:
      containers:
      - name: etl-app
        image: registry.example.com/etl-pipeline:1.0.0
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        env:
        - name: MINIO_ENDPOINT
          valueFrom:
            configMapKeyRef:
              name: etl-config
              key: minio_endpoint
        - name: MINIO_ROOT_PASSWORD
          valueFrom:
            secretKeyRef:
              name: etl-secrets
              key: minio_password
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
```

### 3. ConfigMaps et Secrets

```bash
# Créer ConfigMap
kubectl create configmap etl-config \
  --from-file=config/ \
  -n data

# Créer Secrets
kubectl create secret generic etl-secrets \
  --from-literal=minio_password=<password> \
  --from-literal=db_password=<password> \
  -n data
```

### 4. Déploiement

```bash
# Appliquer les manifests
kubectl apply -f k8s/

# Vérifier le déploiement
kubectl get deployments -n data
kubectl get pods -n data -w

# Logs
kubectl logs -f deployment/etl-pipeline -n data

# Rollback en cas de problème
kubectl rollout undo deployment/etl-pipeline -n data
```

## Déploiement sur Cloud (AWS)

### ECS Deployment

```bash
# Créer ECS task definition
aws ecs register-task-definition \
  --cli-input-json file://task-definition.json

# Créer ECS service
aws ecs create-service \
  --cluster etl-cluster \
  --service-name etl-pipeline \
  --task-definition etl-pipeline:1 \
  --desired-count 3
```

### RDS Configuration

```bash
# Créer RDS instance
aws rds create-db-instance \
  --db-instance-identifier etl-db \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --master-username postgres \
  --master-user-password <secure_password>
```

### S3 Configuration

```bash
# Remplacer MinIO par S3
export AWS_ACCESS_KEY_ID=<key>
export AWS_SECRET_ACCESS_KEY=<secret>

# Créer bucket
aws s3 mb s3://etl-data-prod
```

## Configuration de Production

### Airflow Production

```yaml
# airflow.cfg
[core]
sql_alchemy_conn = postgresql://airflow:password@rds-host/airflow
broker_url = amqp://user:password@rabbitmq:5672//
result_backend = redis://redis:6379/0
load_examples = False
parallelism = 32
dag_concurrency = 16
max_active_runs_per_dag = 2
```

### Spark Production

```conf
# spark-defaults.conf
spark.master                    spark://master:7077
spark.driver.memory             2g
spark.executor.memory           4g
spark.executor.cores            4
spark.executor.instances        10
spark.serializer                org.apache.spark.serializer.KryoSerializer
spark.sql.shuffle.partitions    200
spark.dynamicAllocation.enabled true
```

## Monitoring et Alertes

### Prometheus Setup

```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'etl-pipeline'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'spark'
    static_configs:
      - targets: ['spark-master:8080']

  - job_name: 'airflow'
    static_configs:
      - targets: ['airflow:8080']
```

### Alerting Rules

```yaml
# alert.rules
groups:
  - name: etl_alerts
    rules:
      - alert: PipelineError
        expr: etl_pipeline_errors_total > 5
        for: 5m
        annotations:
          summary: "ETL Pipeline has too many errors"

      - alert: HighMemoryUsage
        expr: spark_executor_memory_usage > 0.9
        for: 10m
        annotations:
          summary: "Spark executor memory usage high"
```

## Backup et Disaster Recovery

### Backup Strategy

```bash
# Daily backup de PostgreSQL
0 2 * * * pg_dump -h localhost -U postgres etl_db | gzip > /backups/etl_db_$(date +\%Y\%m\%d).sql.gz

# Weekly backup de MinIO
0 3 * * 0 mc mirror minio/etl-data /backups/etl-data-$(date +\%Y\%m\%d)
```

### Recovery

```bash
# Restore PostgreSQL
gunzip < /backups/etl_db_20240101.sql.gz | psql -U postgres etl_db

# Restore MinIO
mc mirror /backups/etl-data-20240101 minio/etl-data
```

## Performance Tuning

### Spark Tuning

```python
spark = SparkSession.builder \
    .config("spark.sql.shuffle.partitions", "200") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
    .getOrCreate()
```

### Database Tuning

```sql
-- PostgreSQL indexes
CREATE INDEX idx_etl_extraction_date ON extracted_data(extracted_at);
CREATE INDEX idx_etl_source ON extracted_data(source);

-- Analyze for query planner
ANALYZE extracted_data;
```

## Logging et Audit

### Structured Logging

```python
import logging
from pythonjsonlogger import jsonlogger

handler = logging.FileHandler('/var/log/etl/etl.log')
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger.addHandler(handler)
```

### Audit Trail

```python
@audit_log
def load_to_minio(data, bucket):
    """Log all data loading operations"""
    logger.info(f"Loading {len(data)} records to {bucket}")
    # ... operation ...
    logger.info(f"Successfully loaded to {bucket}")
```

## Troubleshooting Production

### Memory Leaks

```bash
# Monitor memory usage
kubectl top pod <pod-name> -n data --containers

# Increase memory limits if needed
kubectl set resources deployment etl-pipeline \
  -n data \
  --limits=memory=8Gi,cpu=4
```

### Performance Issues

```sql
-- Identify slow queries
SELECT query, calls, total_time, mean_time 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;

-- Check Spark job UI
# http://spark-master:8080/jobs
```

### Failed DAGs

```bash
# Retry failed DAG run
airflow dags test etl_pipeline_main 2024-01-01

# Get DAG logs
airflow tasks logs etl_pipeline_main extract_web_data 2024-01-01
```

## Maintenance Régulière

### Nettoyage des logs

```bash
# Archiver les logs anciens
find /var/log/etl -name "*.log" -mtime +30 -exec gzip {} \;

# Supprimer les logs de plus de 90 jours
find /var/log/etl -name "*.gz" -mtime +90 -delete
```

### Updates de sécurité

```bash
# Scanner de vulnérabilités
trivy image etl-pipeline:1.0.0

# Builder une image avec les patches
docker build --build-arg BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ') -t etl-pipeline:1.0.1 .
```

## Checklist de Production

- [ ] TLS/SSL configuré
- [ ] Secrets Manager (Vault, AWS Secrets Manager)
- [ ] Logs centralisés (ELK Stack, CloudWatch)
- [ ] Monitoring actif (Prometheus, Grafana)
- [ ] Alertes configurées
- [ ] Backups testés
- [ ] Plan de disaster recovery
- [ ] Documentation complète
- [ ] Runbooks pour incidents
- [ ] Permissions RBAC/IAM

