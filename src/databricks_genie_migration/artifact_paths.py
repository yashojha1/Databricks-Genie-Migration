"""
artifact_paths.py
-----------------
Path helpers for the artifacts directory.

Layout:
    <OUT_DIR>/<DD-MM-YYYY>/<genie name>/
        <genie name>_<HHMMSS>_source.json            (export, step 1)
        <genie name>_<HHMMSS>_target.json            (transform, step 2)
        <genie name>_<HHMMSS>_deploy_result.json  (deploy response, step 3)

All files from one pipeline run share the same <genie name>_<HHMMSS> prefix,
so re-running the same Genie on the same day never overwrites earlier runs.
"""

import os
import re
from datetime import datetime

SOURCE_SUFFIX = "_source.json"
TARGET_SUFFIX = "_target.json"
DEPLOY_SUFFIX = "_deploy_result.json"

_INVALID_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_MAX_NAME_LEN = 80


def safe_name(name: str, fallback: str) -> str:
    """Make a string safe to use as a Windows/Linux folder or file name."""
    cleaned = _INVALID_CHARS.sub("_", name or "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip().rstrip(". ")
    cleaned = cleaned[:_MAX_NAME_LEN].rstrip(". ")
    return cleaned or fallback


def export_path(out_dir: str, title: str, space_id: str, now: datetime = None) -> str:
    """Return (and create the folder for) the export file path of a new run."""
    now = now or datetime.now()
    name = safe_name(title, space_id)
    folder = os.path.join(out_dir, now.strftime("%d-%m-%Y"), name)
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, f"{name}_{now.strftime('%H%M%S')}{SOURCE_SUFFIX}")


def sibling_path(in_file: str, from_suffix: str, to_suffix: str, default_name: str) -> str:
    """
    Derive the next artifact's path from the previous one in the same run folder,
    e.g. ..._source.json -> ..._target.json. Falls back to <folder>/<default_name>
    when the input file doesn't follow the naming convention.
    """
    folder, base = os.path.split(os.path.abspath(in_file))
    if base.endswith(from_suffix):
        return os.path.join(folder, base[: -len(from_suffix)] + to_suffix)
    return os.path.join(folder, default_name)
