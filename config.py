"""
config.py
---------
Loads all environment variables from the .env file and exposes them
as a typed Config object used across all modules.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load .env file from the project root (same directory as this file)
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))


def _require(key: str) -> str:
    """Read a required env var; raise a clear error if missing or empty."""
    val = os.getenv(key, "").strip()
    if not val:
        raise EnvironmentError(
            f"[CONFIG] Required environment variable '{key}' is missing or empty. "
            f"Check your .env file."
        )
    return val


def _optional(key: str, default: str = "") -> str:
    """Read an optional env var with a fallback default."""
    return os.getenv(key, default).strip()


VALID_AUTH_TYPES = ("pat", "spn")


@dataclass(frozen=True)
class Config:
    # Authentication
    auth_type: str              # "pat" or "spn"
    azure_tenant_id: str        # SPN only (shared by source and target)

    # Source workspace (Genie space is exported from here)
    source_host: str
    source_token: str           # PAT only
    source_client_id: str       # SPN only
    source_client_secret: str   # SPN only
    source_space_id: str
    source_catalog: str

    # Target workspace (Genie space is deployed here)
    target_host: str
    target_token: str           # PAT only
    target_client_id: str       # SPN only
    target_client_secret: str   # SPN only
    target_warehouse_id: str
    target_catalog: str

    # Schema mapping (parsed dict)
    schema_map: dict

    # Deployment settings
    target_space_id: str        # blank = create new; filled = update existing
    target_parent_path: str
    title_suffix: str

    # Artifact storage
    out_dir: str


def load_config() -> Config:
    """Parse and validate all environment variables, return a Config instance."""

    # Parse SCHEMA_MAP string  →  {"source_schema": "target_schema", ...}
    schema_map_str = _optional("SCHEMA_MAP", "")
    schema_map: dict = {}
    for pair in schema_map_str.split(","):
        if ":" in pair:
            k, v = pair.strip().split(":", 1)
            schema_map[k.strip()] = v.strip()

    auth_type = _optional("AUTH_TYPE", "pat").lower()
    if auth_type not in VALID_AUTH_TYPES:
        raise EnvironmentError(
            f"[CONFIG] AUTH_TYPE must be one of {VALID_AUTH_TYPES}, got '{auth_type}'."
        )
    is_spn = auth_type == "spn"
    by_auth = _require if is_spn else _optional
    by_pat = _optional if is_spn else _require

    return Config(
        # Auth
        auth_type            = auth_type,
        azure_tenant_id      = by_auth("AZURE_TENANT_ID"),

        # Source
        source_host          = _require("SOURCE_HOST").rstrip("/"),
        source_token         = by_pat("SOURCE_TOKEN"),
        source_client_id     = by_auth("SOURCE_CLIENT_ID"),
        source_client_secret = by_auth("SOURCE_CLIENT_SECRET"),
        source_space_id      = _require("SOURCE_SPACE_ID"),
        source_catalog       = _require("SOURCE_CATALOG"),

        # Target
        target_host          = _require("TARGET_HOST").rstrip("/"),
        target_token         = by_pat("TARGET_TOKEN"),
        target_client_id     = by_auth("TARGET_CLIENT_ID"),
        target_client_secret = by_auth("TARGET_CLIENT_SECRET"),
        target_warehouse_id  = _require("TARGET_WAREHOUSE_ID"),
        target_catalog       = _require("TARGET_CATALOG"),

        # Mapping
        schema_map           = schema_map,

        # Deployment
        target_space_id      = _optional("TARGET_SPACE_ID", ""),
        target_parent_path   = _optional("TARGET_PARENT_PATH", "/Workspace/eltl/Genie/UAT"),
        title_suffix         = _optional("TITLE_SUFFIX", ""),

        # Storage
        out_dir              = _optional("OUT_DIR", "./artifacts"),
    )
