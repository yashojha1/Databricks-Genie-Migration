"""
deploy_space.py
---------------
Step 3 of the Genie Space Promotion Framework.

Reads the UAT-ready Genie space JSON produced by ``transform_space`` and
deploys it to the UAT Databricks workspace via the Management API.

Deployment behaviour
--------------------
- If ``UAT_SPACE_ID`` is **blank** in .env → Creates a new Genie space (POST).
- If ``UAT_SPACE_ID`` is **filled** in .env → Updates the existing space (PATCH).

After a successful first-time deployment the console prints the new Space ID.
Copy that value into ``UAT_SPACE_ID`` in your .env so future runs update
the same space rather than creating a new one.

All configuration is read from the Config object (populated via .env).
"""

import json
import os
import sys

import requests

from config import Config


def deploy_space(in_file: str, cfg: Config) -> None:
    """
    Deploy (create or update) a Genie space in the UAT workspace.

    Parameters
    ----------
    in_file : str
        Path to the transformed UAT JSON file (output of ``transform_space``).
    cfg : Config
        Fully populated configuration object loaded from environment variables.

    Raises
    ------
    SystemExit
        On any HTTP error from the UAT workspace API.
    """

    headers = {
        "Authorization": f"Bearer {cfg.uat_token}",
        "Content-Type":  "application/json",
    }

    # -----------------------------------------------------------------------
    # Ensure the parent folder exists in the UAT workspace
    # -----------------------------------------------------------------------
    mkdirs_url = f"{cfg.uat_host}/api/2.0/workspace/mkdirs"
    mkdirs_resp = requests.post(
        mkdirs_url,
        headers=headers,
        json={"path": cfg.uat_parent_path},
        timeout=30,
    )
    if not mkdirs_resp.ok:
        # Non-fatal: the folder may already exist or the API may not be needed
        print(
            f"[WARN] Could not create parent path '{cfg.uat_parent_path}': "
            f"{mkdirs_resp.text}",
            file=sys.stderr,
        )

    # -----------------------------------------------------------------------
    # Load the transformed payload
    # -----------------------------------------------------------------------
    with open(in_file, encoding="utf-8") as f:
        space = json.load(f)

    # Build the deployment payload
    payload = {
        "title":            space.get("title", "Genie Space") + cfg.title_suffix,
        "description":      space.get("description", "Promoted from DEV via CI/CD pipeline"),
        "warehouse_id":     cfg.uat_warehouse_id,
        "serialized_space": space["serialized_space"],
    }

    # -----------------------------------------------------------------------
    # Create (POST) or Update (PATCH)
    # -----------------------------------------------------------------------
    if cfg.uat_space_id:
        # ---- UPDATE existing space ----------------------------------------
        url = f"{cfg.uat_host}/api/2.0/genie/spaces/{cfg.uat_space_id}"
        print(f"[DEPLOY] Updating existing Genie space in UAT...")
        print(f"         URL      : {url}")
        resp = requests.patch(url, headers=headers, json=payload, timeout=30)
    else:
        # ---- CREATE new space -----------------------------------------------
        payload["parent_path"] = cfg.uat_parent_path
        url = f"{cfg.uat_host}/api/2.0/genie/spaces"
        print(f"[DEPLOY] Creating new Genie space in UAT...")
        print(f"         URL      : {url}")
        resp = requests.post(url, headers=headers, json=payload, timeout=30)

    # -----------------------------------------------------------------------
    # Handle the response
    # -----------------------------------------------------------------------
    if not resp.ok:
        print(f"[ERROR] HTTP {resp.status_code}: {resp.text}", file=sys.stderr)
        sys.exit(1)

    result = resp.json()

    print(f"[OK] Deployment successful!")
    print(f"     Space ID  : {result.get('space_id')}")
    print(f"     Title     : {result.get('title')}")
    print(f"     Warehouse : {result.get('warehouse_id')}")

    # Remind the user to persist the new Space ID if this was a first-time creation
    if not cfg.uat_space_id:
        print()
        print("━" * 60)
        print("ACTION REQUIRED — Save the UAT Space ID for future runs:")
        print(f"  Open .env and set:  UAT_SPACE_ID={result.get('space_id')}")
        print("  This prevents duplicate spaces on subsequent promotions.")
        print("━" * 60)
