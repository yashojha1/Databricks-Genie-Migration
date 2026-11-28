"""
auth.py
-------
Builds Authorization headers for Databricks REST calls.

Supported modes (selected via AUTH_TYPE in .env):
  - pat : Personal Access Token per workspace (SOURCE_TOKEN / TARGET_TOKEN)
  - spn : Microsoft Entra ID service principal (OAuth M2M client credentials)
          using AZURE_TENANT_ID plus a per-workspace client ID / secret
          (SOURCE_CLIENT_ID / SOURCE_CLIENT_SECRET, TARGET_CLIENT_ID / TARGET_CLIENT_SECRET).
"""

import sys
import time

import requests

from .config import Config

# Well-known Entra ID application ID of the Azure Databricks resource.
AZURE_DATABRICKS_RESOURCE_ID = "2ff814a6-3304-4ab8-85cb-cd0e6f879c1d"

_token_cache: dict = {}


def _get_spn_token(tenant_id: str, client_id: str, client_secret: str) -> str:
    cache_key = (tenant_id, client_id)
    cached = _token_cache.get(cache_key)
    # Refresh 5 minutes before expiry
    if cached and cached["expires_at"] - 300 > time.time():
        return cached["access_token"]

    url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
    resp = requests.post(
        url,
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
            "scope": f"{AZURE_DATABRICKS_RESOURCE_ID}/.default",
        },
        timeout=30,
    )
    if not resp.ok:
        try:
            detail = resp.json().get("error_description", resp.text)
        except ValueError:
            detail = resp.text
        print(
            f"[ERROR] SPN token request failed for client '{client_id}' "
            f"(HTTP {resp.status_code}): {detail}",
            file=sys.stderr,
        )
        sys.exit(1)

    body = resp.json()
    _token_cache[cache_key] = {
        "access_token": body["access_token"],
        "expires_at": time.time() + int(body.get("expires_in", 3600)),
    }
    return body["access_token"]


def get_auth_headers(cfg: Config, workspace: str) -> dict:
    """
    Return request headers for the given workspace ("source" or "target").
    """
    if workspace == "source":
        token, client_id, client_secret = (
            cfg.source_token,
            cfg.source_client_id,
            cfg.source_client_secret,
        )
    elif workspace == "target":
        token, client_id, client_secret = (
            cfg.target_token,
            cfg.target_client_id,
            cfg.target_client_secret,
        )
    else:
        raise ValueError(
            f"Unknown workspace '{workspace}'. Expected 'source' or 'target'."
        )

    if cfg.auth_type == "spn":
        token = _get_spn_token(cfg.azure_tenant_id, client_id, client_secret)

    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
