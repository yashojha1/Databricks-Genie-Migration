"""
main.py
-------
Genie Space Promotion Framework — Entry Point

Orchestrates the three-step promotion pipeline:
  1. Export    – fetch the Genie space from the source workspace
  2. Transform – rewrite catalog/schema identifiers for the target workspace
  3. Deploy    – push the transformed space to the target workspace

Usage
-----
    python main.py

All runtime values are read from the .env file in the project root.
No command-line arguments are needed; just edit .env and run this file.
"""

import sys
import time

from .config import load_config
from .pipeline.export_space import export_genie_space
from .pipeline.transform_space import transform_space
from .pipeline.deploy_space import deploy_space


BANNER = """
╔══════════════════════════════════════════════════════════╗
║    Genie Space Promotion Framework  (SOURCE → TARGET)    ║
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

    auth_label = "SPN (Entra ID OAuth M2M)" if cfg.auth_type == "spn" else "PAT"
    print(f"  Auth type        : {auth_label}")
    print(f"  Source workspace : {cfg.source_host}")
    print(f"  Target workspace : {cfg.target_host}")
    print(f"  Genie Space      : {cfg.source_space_id}")
    print(f"  Catalog map      : {cfg.source_catalog} → {cfg.target_catalog}")
    if cfg.schema_map:
        print(f"  Schema map       : {cfg.schema_map}")
    mode = "UPDATE existing space" if cfg.target_space_id else "CREATE new space"
    print(f"  Deploy mode      : {mode}")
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
