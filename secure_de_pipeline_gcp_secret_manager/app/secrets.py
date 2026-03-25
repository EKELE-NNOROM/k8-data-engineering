from __future__ import annotations

import json
import os
from google.cloud import secretmanager


def get_db_credentials() -> tuple[str, str]:
    project_id = os.getenv("GCP_PROJECT_ID")
    secret_id = os.getenv("DB_SECRET_ID", "db-credentials")

    if not project_id:
        raise ValueError("GCP_PROJECT_ID environment variable is required")

    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    payload = response.payload.data.decode("utf-8")
    creds = json.loads(payload)

    username = creds.get("username")
    password = creds.get("password")

    if not username or not password:
        raise ValueError("Secret payload must contain 'username' and 'password' keys")

    return username, password
