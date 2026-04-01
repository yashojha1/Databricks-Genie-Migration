"""
main.py
-------
Genie Space Promotion Framework — Entry Point

Orchestrates the three-step promotion pipeline:
  1. Export  – fetch the Genie space from DEV workspace
  2. Transform – rewrite catalog/schema identifiers for UAT
  3. Deploy  – push the transformed space to UAT workspace

Usage
-----
    python main.py

All runtime values are read from the .env file in the project root.
No command-line arguments are needed; just edit .env and run this file.
"""

import sys
import time

from config import load_config
from export_space import export_genie_space
from transform_space import transform_space
from deploy_space import deploy_space


BANNER = """
╔══════════════════════════════════════════════════════════╗
║       Genie Space Promotion Framework  (DEV → UAT)       ║
╚══════════════════════════════════════════════════════════╝
"""


def main() -> None:
    print(BANNER)

    # ------------------------------------------------------------------
    # Load and validate all environment variables
    # ------------------------------------------------------------------
    print("Loading configuration from .env ...")
    try:
        cfg = load_config()
    except EnvironmentError as exc:
        print(f"\n[FATAL] {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"  DEV workspace : {cfg.dev_host}")
    print(f"  UAT workspace : {cfg.uat_host}")
    print(f"  Genie Space   : {cfg.dev_space_id}")
    print(f"  Catalog map   : {cfg.dev_catalog} → {cfg.uat_catalog}")
    if cfg.schema_map:
        print(f"  Schema map    : {cfg.schema_map}")
    mode = "UPDATE existing space" if cfg.uat_space_id else "CREATE new space"
    print(f"  Deploy mode   : {mode}")
    print()

    start = time.time()

    # ------------------------------------------------------------------
    # Step 1 — Export
    # ------------------------------------------------------------------
    print("=" * 60)
    print("STEP 1/3 — EXPORT")
    print("=" * 60)
    exported_file = export_genie_space(cfg)
    print()

    # ------------------------------------------------------------------
    # Step 2 — Transform
    # ------------------------------------------------------------------
    print("=" * 60)
    print("STEP 2/3 — TRANSFORM")
    print("=" * 60)
    transformed_file = transform_space(exported_file, cfg)
    print()

    # ------------------------------------------------------------------
    # Step 3 — Deploy
    # ------------------------------------------------------------------
    print("=" * 60)
    print("STEP 3/3 — DEPLOY")
    print("=" * 60)
    deploy_space(transformed_file, cfg)
    print()

    # ------------------------------------------------------------------
    # Done
    # ------------------------------------------------------------------
    elapsed = time.time() - start
    print("=" * 60)
    print(f"[DONE] Promotion pipeline completed in {elapsed:.1f}s")
    print("=" * 60)


if __name__ == "__main__":
    main()
