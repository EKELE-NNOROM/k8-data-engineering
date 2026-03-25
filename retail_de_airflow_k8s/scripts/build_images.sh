#!/usr/bin/env bash
set -euo pipefail

REGISTRY="${REGISTRY:-YOUR_DOCKERHUB_USERNAME}"
AIRFLOW_IMAGE="${REGISTRY}/retail-airflow-pipeline:latest"
MOCK_API_IMAGE="${REGISTRY}/retail-mock-orders-api:latest"

echo "Building ${AIRFLOW_IMAGE}"
docker build -t "${AIRFLOW_IMAGE}" -f Dockerfile.airflow .

echo "Building ${MOCK_API_IMAGE}"
docker build -t "${MOCK_API_IMAGE}" -f Dockerfile.mockapi .

echo "Pushing ${AIRFLOW_IMAGE}"
docker push "${AIRFLOW_IMAGE}"

echo "Pushing ${MOCK_API_IMAGE}"
docker push "${MOCK_API_IMAGE}"

echo "Done. Update Kubernetes manifests if you changed image names."
