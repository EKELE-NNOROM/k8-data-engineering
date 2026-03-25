# Secure Data Engineering Pipeline with GCP Secret Manager

This project is a small but realistic end-to-end data engineering example that extracts records from an API, transforms them with Pandas, loads curated data into PostgreSQL, and orchestrates execution with Apache Airflow on Kubernetes. It uses **Google Cloud Secret Manager** to store the runtime database credentials and a **Kubernetes Secret** only to mount a GCP service account key file for Google API authentication.

## What this project demonstrates

- Runtime secret retrieval from Google Cloud Secret Manager
- Batch ETL design with clear extract, transform, and load stages
- Upsert-based loading into PostgreSQL
- Airflow task orchestration
- Kubernetes deployment manifests with inline comments
- Docker packaging for the ETL application

## Architecture

```text
Source API
   -> ETL container
   -> Google Cloud Secret Manager for DB credentials
   -> PostgreSQL warehouse
   -> Airflow DAG triggers and monitors execution
   -> Kubernetes runs all containers
```

## Project layout

```text
secure_de_pipeline_gcp_secret_manager/
├── app/
│   ├── extract.py
│   ├── load.py
│   ├── pipeline.py
│   ├── secrets.py
│   └── transform.py
├── dags/
│   └── secure_pipeline_dag.py
├── k8s/
│   ├── airflow.yaml
│   ├── gcp-key-secret.example.yaml
│   ├── namespace.yaml
│   ├── pipeline-deployment.yaml
│   └── postgres.yaml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Prerequisites

- Docker
- Kubernetes cluster
- kubectl
- gcloud CLI
- A GCP project with Secret Manager API enabled

## Step 1: Create the secret in GCP Secret Manager

Create the secret:

```bash
gcloud secrets create db-credentials --replication-policy=automatic
```

Add a JSON payload containing the application database credentials:

```bash
printf '{"username":"bootstrap_user","password":"bootstrap_pass"}' | gcloud secrets versions add db-credentials --data-file=-
```

## Step 2: Create the Kubernetes Secret for the GCP key file

This project does **not** use GCP service account impersonation. Instead, it mounts a service account key file into the pod.

Create the Kubernetes secret from your downloaded service account key JSON:

```bash
kubectl create namespace de-demo

kubectl create secret generic gcp-service-account-key   --namespace de-demo   --from-file=key.json=/path/to/your/service-account.json
```

The service account used by that key file needs permission to read secrets:

- `roles/secretmanager.secretAccessor`

## Step 3: Build and push the ETL image

Build:

```bash
docker build -t your-repo/secure-de-pipeline:latest .
```

Push:

```bash
docker push your-repo/secure-de-pipeline:latest
```

Then update `k8s/pipeline-deployment.yaml` and replace:

```text
your-repo/secure-de-pipeline:latest
```

with your actual image name.

## Step 4: Deploy Kubernetes resources

Apply the manifests:

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/airflow.yaml
kubectl apply -f k8s/pipeline-deployment.yaml
```

## Step 5: Port-forward the Airflow UI

```bash
kubectl port-forward -n de-demo svc/airflow-webserver 8080:8080
```

Then open:

```text
http://localhost:8080
```

## How the secret flow works

1. The ETL pod starts in Kubernetes.
2. Kubernetes mounts the GCP service account key from the `gcp-service-account-key` Secret.
3. The Google client library uses `GOOGLE_APPLICATION_CREDENTIALS=/var/secrets/google/key.json`.
4. The ETL code calls Secret Manager and retrieves the latest version of `db-credentials`.
5. The ETL uses the returned username and password to connect to PostgreSQL.

## Important environment variables

The deployment passes these variables to the ETL container:

- `GCP_PROJECT_ID`
- `DB_SECRET_ID`
- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `SOURCE_API_URL`
- `GOOGLE_APPLICATION_CREDENTIALS`

## Notes and limitations

- The Postgres storage uses `emptyDir`, so it is ephemeral.
- The Airflow metadata DB uses SQLite for demo simplicity.
- The DAG in the ConfigMap demonstrates orchestration structure, but in a fuller setup you would likely mount the ETL image into an Airflow worker or use KubernetesPodOperator.
- For production, replace `emptyDir` with a PVC and move Airflow to Postgres or Cloud SQL.

## Suggested production upgrades

- Replace SQLite with Postgres for Airflow metadata
- Replace `emptyDir` with PersistentVolumeClaims
- Use `KubernetesPodOperator` to run the ETL image as a separate task pod
- Add data quality checks and alerts
- Add CI/CD for image build and deploy
- Move from service account key files to Workload Identity when appropriate

## Cleanup

```bash
kubectl delete namespace de-demo
```
