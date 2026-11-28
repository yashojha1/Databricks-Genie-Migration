"""
deploy_space.py
---------------
Step 3 of the Genie Space Promotion Framework.

Reads the target-ready Genie space JSON produced by ``transform_space`` and
deploys it to the target Databricks workspace via the Management API.

Deployment behaviour
--------------------
- If ``TARGET_SPACE_ID`` is **blank** in .env → Creates a new Genie space (POST).
- If ``TARGET_SPACE_ID`` is **filled** in .env → Updates the existing space (PATCH).

After a successful first-time deployment the console prints the new Space ID.
Copy that value into ``TARGET_SPACE_ID`` in your .env so future runs update
the same space rather than creating a new one.

All configuration is read from the Config object (populated via .env).
"""

import json
import sys

import requests

from ..artifact_paths import DEPLOY_SUFFIX, TARGET_SUFFIX, sibling_path
from ..auth import get_auth_headers
from ..config import Config, load_config


def deploy_space(in_file: str, cfg: Config) -> None:
    """
    Deploy (create or update) a Genie space in the target workspace.

    Parameters
    ----------
    in_file : str
        Path to the transformed target JSON file (output of ``transform_space``).
    cfg : Config
        Fully populated configuration object loaded from environment variables.

    Raises
    ------
    SystemExit
        On any HTTP error from the target workspace API.
    """

    headers = get_auth_headers(cfg, "target")

    # -----------------------------------------------------------------------
    # Ensure the parent folder exists in the target workspace
    # -----------------------------------------------------------------------
    mkdirs_url = f"{cfg.target_host}/api/2.0/workspace/mkdirs"
    mkdirs_resp = requests.post(
        mkdirs_url,
        headers=headers,
        json={"path": cfg.target_parent_path},
        timeout=30,
    )
    if not mkdirs_resp.ok:
        # Non-fatal: the folder may already exist or the API may not be needed
        print(
            f"[WARN] Could not create parent path '{cfg.target_parent_path}': "
            f"{mkdirs_resp.text}",
            file=sys.stderr,
        )

    # -----------------------------------------------------------------------
    # Load the transformed payload
    # -----------------------------------------------------------------------
    with open(in_file, encoding="utf-8") as f:
        space = json.load(f)

    # --- Fix join_specs in serialized_space if needed ---
    try:
        sspace = json.loads(space["serialized_space"])
        join_specs = sspace.get("instructions", {}).get("join_specs", [])
        for join in join_specs:
            if "sql" in join:
                join["sql"] = [
                    line for line in join["sql"] if not line.strip().startswith("--rt=")
                ]
        space["serialized_space"] = json.dumps(sspace, separators=(",", ":"))
    except Exception as e:
        print(
            f"[WARN] Could not clean join_specs in serialized_space: {e}",
            file=sys.stderr,
        )

    # Build the deployment payload
    payload = {
        "title": space.get("title", "Genie Space") + cfg.title_suffix,
        "description": space.get(
            "description", "Promoted via Genie Space Promotion Framework"
        ),
        "warehouse_id": cfg.target_warehouse_id,
        "serialized_space": space["serialized_space"],
    }

    # -----------------------------------------------------------------------
    # Create (POST) or Update (PATCH)
    # -----------------------------------------------------------------------
    if cfg.target_space_id:
        # ---- UPDATE existing space ----------------------------------------
        url = f"{cfg.target_host}/api/2.0/genie/spaces/{cfg.target_space_id}"
        print(f"[DEPLOY] Updating existing Genie space in the target workspace...")
        print(f"         URL      : {url}")
        resp = requests.patch(url, headers=headers, json=payload, timeout=30)
    else:
        # ---- CREATE new space -----------------------------------------------
        payload["parent_path"] = cfg.target_parent_path
        url = f"{cfg.target_host}/api/2.0/genie/spaces"
        print(f"[DEPLOY] Creating new Genie space in the target workspace...")
        print(f"         URL      : {url}")
        resp = requests.post(url, headers=headers, json=payload, timeout=30)

    # -----------------------------------------------------------------------
    # Handle the response
    # -----------------------------------------------------------------------
    if not resp.ok:
        print(f"[ERROR] HTTP {resp.status_code}: {resp.text}", file=sys.stderr)
        sys.exit(1)

    result = resp.json()

    result_file = sibling_path(
        in_file, TARGET_SUFFIX, DEPLOY_SUFFIX, "deploy_result.json"
    )
    with open(result_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(f"[OK] Deployment successful!")
    print(f"     Space ID  : {result.get('space_id')}")
    print(f"     Title     : {result.get('title')}")
    print(f"     Warehouse : {result.get('warehouse_id')}")
    print(f"     Saved to  : {result_file}")

    # Remind the user to persist the new Space ID if this was a first-time creation
    if not cfg.target_space_id:
        print()
        print("━" * 60)
        print("ACTION REQUIRED — Save the target Space ID for future runs:")
        print(f"  Open .env and set:  TARGET_SPACE_ID={result.get('space_id')}")
        print("  This prevents duplicate spaces on subsequent promotions.")
        print("━" * 60)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Deploy a Genie space JSON to the target workspace."
    )
    parser.add_argument("in_file", help="Path to the Genie space JSON file to deploy.")
    args = parser.parse_args()

    cfg = load_config()
    deploy_space(args.in_file, cfg)
