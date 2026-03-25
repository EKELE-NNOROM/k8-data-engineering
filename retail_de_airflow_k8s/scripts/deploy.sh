#!/usr/bin/env bash
set -euo pipefail

kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-configmap.yaml
kubectl apply -f k8s/02-secrets.yaml
kubectl apply -f k8s/03-warehouse-postgres.yaml
kubectl apply -f k8s/04-airflow-postgres.yaml
kubectl apply -f k8s/05-mock-api.yaml
kubectl apply -f k8s/06-airflow-init-job.yaml

echo "Waiting for airflow init job to complete..."
kubectl -n retail-data wait --for=condition=complete job/airflow-init --timeout=300s

kubectl apply -f k8s/07-airflow-webserver.yaml
kubectl apply -f k8s/08-airflow-scheduler.yaml

echo "Deployment submitted. Check status with:"
echo "kubectl -n retail-data get pods"
