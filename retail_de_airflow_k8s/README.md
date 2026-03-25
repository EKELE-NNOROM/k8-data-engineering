# Retail Orders Data Engineering Platform

A realistic end-to-end **Data Engineering** project that uses:

- **Airflow** for task orchestration
- **Kubernetes** for container orchestration
- **PostgreSQL** as both:
  - the **Airflow metadata database**
  - the **analytics warehouse**
- **FastAPI** as a mock source system
- **Python + Pandas + SQLAlchemy** for ingestion, transformation, loading, and data quality checks

This project simulates a production-style pattern:

```text
Mock Orders API -> Extract -> Raw Landing -> Transform -> Curated Load -> Data Quality -> Daily Sales Mart
                                 ^
                                 |
                              Airflow DAG
```

## What this project does

Every pipeline run:

1. Calls a source API to fetch retail orders
2. Saves the raw payload to a landing directory
3. Persists raw records into `orders_raw`
4. Cleans and standardizes the records
5. Loads curated records into `orders_curated`
6. Builds an aggregate mart called `daily_sales_mart`
7. Runs data quality checks

## Repository structure

```text
retail_de_airflow_k8s/
├── app/                         # Pipeline business logic
│   ├── config.py
│   ├── db.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   ├── quality.py
│   ├── tasks.py
│   └── pipeline.py
├── mock_api/
│   └── main.py                  # Mock source API
├── dags/
│   └── orders_pipeline_dag.py   # Airflow DAG
├── k8s/                         # Kubernetes manifests
├── sql/
│   └── demo_queries.sql         # Useful validation queries
├── scripts/
│   ├── build_images.sh
│   └── deploy.sh
├── Dockerfile.airflow
├── Dockerfile.mockapi
├── requirements-airflow.txt
├── requirements-mockapi.txt
└── README.md
```

## Architecture

### Runtime components in Kubernetes

- **mock-orders-api**: source system
- **warehouse-postgres**: analytics warehouse
- **airflow-postgres**: Airflow metadata database
- **airflow-init Job**: initializes Airflow DB and creates admin user
- **airflow-webserver**: Airflow UI
- **airflow-scheduler**: runs scheduled tasks

### Data model

#### `orders_raw`
Stores raw payloads from the API.

#### `orders_curated`
Stores cleaned, typed, deduplicated, analytics-ready orders.

#### `daily_sales_mart`
Stores aggregated daily revenue and order metrics by country.

## Prerequisites

- Docker
- Kubernetes cluster (for example: **minikube**, **kind**, or a managed cluster)
- `kubectl`
- Access to a container registry you can push to

## Image strategy

This project uses **two images**:

1. `airflow-pipeline`:
   - Airflow
   - DAGs
   - ETL code
2. `mock-orders-api`:
   - FastAPI mock source API

Update the image names in:

- `scripts/build_images.sh`
- `k8s/05-mock-api.yaml`
- `k8s/06-airflow-init-job.yaml`
- `k8s/07-airflow-webserver.yaml`
- `k8s/08-airflow-scheduler.yaml`

---

# Quick start

## 1) Build and push images

Edit `scripts/build_images.sh` and replace `YOUR_DOCKERHUB_USERNAME` with your registry namespace.

Then run:

```bash
bash scripts/build_images.sh
```

## 2) Deploy everything to Kubernetes

```bash
bash scripts/deploy.sh
```

This applies:

1. namespace
2. config map
3. secrets
4. analytics warehouse postgres
5. airflow metadata postgres
6. mock source API
7. airflow init job
8. airflow webserver
9. airflow scheduler

## 3) Port-forward the Airflow UI

```bash
kubectl -n retail-data port-forward svc/airflow-webserver 8080:8080
```

Open:

```text
http://localhost:8080
```

Default credentials:

- username: `admin`
- password: `admin123`

## 4) Trigger the DAG

In the Airflow UI, enable and trigger:

```text
orders_pipeline
```

---

# Verification steps

## Check running pods

```bash
kubectl -n retail-data get pods
```

## Check services

```bash
kubectl -n retail-data get svc
```

## View scheduler logs

```bash
kubectl -n retail-data logs deploy/airflow-scheduler
```

## View mock API logs

```bash
kubectl -n retail-data logs deploy/mock-orders-api
```

## Connect to warehouse Postgres

```bash
kubectl -n retail-data exec -it deploy/warehouse-postgres -- psql -U analytics_user -d analytics
```

Then run:

```sql
SELECT COUNT(*) FROM orders_raw;
SELECT COUNT(*) FROM orders_curated;
SELECT * FROM daily_sales_mart ORDER BY order_date DESC, country_code;
```

---

# Airflow DAG design

The DAG uses `PythonOperator` tasks in this order:

1. `create_tables`
2. `extract_orders`
3. `load_raw`
4. `transform_orders`
5. `load_curated`
6. `build_daily_sales_mart`
7. `run_quality_checks`

This reflects a realistic warehouse pipeline with clear stage boundaries.

---

# Environment variables

## Pipeline config

Configured through the `orders-pipeline-config` ConfigMap and `orders-pipeline-secret` Secret.

### ConfigMap values
- `SOURCE_API_URL`
- `WAREHOUSE_DB_HOST`
- `WAREHOUSE_DB_PORT`
- `WAREHOUSE_DB_NAME`
- `WAREHOUSE_DB_USER`
- `RAW_DIR`
- `PROCESSED_DIR`

### Secret values
- `WAREHOUSE_DB_PASSWORD`
- `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`
- `AIRFLOW__CORE__FERNET_KEY`
- `AIRFLOW_ADMIN_USERNAME`
- `AIRFLOW_ADMIN_PASSWORD`

---

# Notes on realism

This project is intentionally realistic, but still runnable as a portfolio/demo project.

A production version would typically add:

- object storage for raw landing (S3 / GCS / ADLS)
- dbt for warehouse transformations
- Great Expectations or Soda for richer data quality
- separate dev / staging / prod overlays
- CI/CD pipeline
- metrics and observability
- secret rotation
- lineage metadata
- incremental watermarks / CDC
- partitioning strategy in warehouse tables

---

# Local development (optional)

You can also run pieces locally outside Kubernetes.

## Run mock API locally

```bash
pip install -r requirements-mockapi.txt
uvicorn mock_api.main:app --host 0.0.0.0 --port 9000
```

## Run pipeline locally

Start a local Postgres and set env vars first, then:

```bash
pip install -r requirements-airflow.txt
python -m app.pipeline
```

---

# Troubleshooting

## Airflow webserver not starting
Check:
```bash
kubectl -n retail-data logs deploy/airflow-webserver
```

## DAG does not appear
Make sure:
- the Airflow image was rebuilt after DAG changes
- `dags/orders_pipeline_dag.py` exists in the image
- `AIRFLOW__CORE__DAGS_FOLDER=/opt/airflow/dags`

## Pipeline fails on DB connection
Verify:
- `warehouse-postgres` pod is running
- warehouse service name is `warehouse-postgres`
- password in secret matches the warehouse deployment env var

## Init job failed
Inspect:
```bash
kubectl -n retail-data logs job/airflow-init
```

---

# Demo SQL

See `sql/demo_queries.sql` for a few useful validation queries.

---

# Cleanup

```bash
kubectl delete namespace retail-data
```
