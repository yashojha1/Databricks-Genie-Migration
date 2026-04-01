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


@dataclass(frozen=True)
class Config:
    # DEV workspace
    dev_host: str
    dev_token: str
    dev_space_id: str
    dev_catalog: str

    # UAT workspace
    uat_host: str
    uat_token: str
    uat_warehouse_id: str
    uat_catalog: str

    # Schema mapping (parsed dict)
    schema_map: dict

    # Deployment settings
    uat_space_id: str       # blank = create new; filled = update existing
    uat_parent_path: str
    title_suffix: str

    # Artifact storage
    out_dir: str


def load_config() -> Config:
    """Parse and validate all environment variables, return a Config instance."""

    # Parse SCHEMA_MAP string  →  {"dev_schema": "uat_schema", ...}
    schema_map_str = _optional("SCHEMA_MAP", "")
    schema_map: dict = {}
    for pair in schema_map_str.split(","):
        if ":" in pair:
            k, v = pair.strip().split(":", 1)
            schema_map[k.strip()] = v.strip()

    return Config(
        # DEV
        dev_host        = _require("DEV_HOST").rstrip("/"),
        dev_token       = _require("DEV_TOKEN"),
        dev_space_id    = _require("DEV_SPACE_ID"),
        dev_catalog     = _require("DEV_CATALOG"),

        # UAT
        uat_host        = _require("UAT_HOST").rstrip("/"),
        uat_token       = _require("UAT_TOKEN"),
        uat_warehouse_id= _require("UAT_WAREHOUSE_ID"),
        uat_catalog     = _require("UAT_CATALOG"),

        # Mapping
        schema_map      = schema_map,

        # Deployment
        uat_space_id    = _optional("UAT_SPACE_ID", ""),
        uat_parent_path = _optional("UAT_PARENT_PATH", "/Workspace/eltl/Genie/UAT"),
        title_suffix    = _optional("TITLE_SUFFIX", " [UAT]"),

        # Storage
        out_dir         = _optional("OUT_DIR", "./artifacts"),
    )
