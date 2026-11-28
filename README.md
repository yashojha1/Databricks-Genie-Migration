<div align="center">

# 🧞 Databricks Genie Migration

**Promote Databricks Genie Spaces between workspaces and environments with confidence.**

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Databricks](https://img.shields.io/badge/Databricks-FF3621?logo=databricks&logoColor=white)](https://www.databricks.com/)
[![License](https://img.shields.io/badge/License-Not%20Specified-lightgrey)](#license)

Export a Genie Space, rewrite environment-specific references, and deploy it to another Databricks workspace—all from a simple CLI workflow.

[Features](#-features) • [Quick Start](#-quick-start) • [Configuration](#-configuration) • [How It Works](#-how-it-works) • [Troubleshooting](#-troubleshooting)

</div>

---

## 📋 Overview

**Databricks Genie Migration** automates environment promotion for Databricks Genie Spaces. It reads a source Space, transforms workspace-specific metadata and SQL references, and creates or updates the corresponding Space in a target workspace.

The migration pipeline handles:

- Source and target catalogs
- Schema mappings
- SQL and serialized Space metadata
- Personal Access Token (PAT) or Microsoft Entra ID service principal authentication
- Create and update deployment modes
- Timestamped JSON artifacts for auditing and recovery

## ✨ Features

- 🔄 **End-to-end promotion** — export, transform, and deploy in one command
- 🔐 **Flexible authentication** — PAT or OAuth M2M using Entra ID service principals
- 🗺️ **Schema transformation** — map source schemas to target schemas
- 🗃️ **Catalog replacement** — automatically update source catalog references
- 📦 **Artifact history** — save source, transformed, and deployment JSON files
- 🆕 **Create or update** — deploy a new Space or update an existing target Space
- 🧪 **Pre-deployment fixes** — utility support for serialized Space files
- 🪟 **Cross-platform setup** — works on macOS, Linux, and Windows

## 🏗️ How It Works

```mermaid
flowchart LR
    A[Source Databricks Workspace] -->|Export Genie JSON| B[Export]
    B -->|Catalog and schema mapping| C[Transform]
    C -->|Create or update| D[Deploy]
    D --> E[Target Databricks Workspace]

    B -.-> F[Source Artifact]
    C -.-> G[Target Artifact]
    D -.-> H[Deployment Result]
```

| Step | Module | Result |
|---|---|---|
| 1. Export | `src/databricks_genie_migration/pipeline/export_space.py` | Downloads the Genie Space JSON from the source workspace |
| 2. Transform | `src/databricks_genie_migration/pipeline/transform_space.py` | Updates catalogs, schemas, SQL, and Space metadata |
| 3. Deploy | `src/databricks_genie_migration/pipeline/deploy_space.py` | Creates or updates the Genie Space in the target workspace |

Additional utilities include:

- `scripts/fix_serialized_space.py` — repairs or normalizes serialized Space content
- `src/databricks_genie_migration/artifact_paths.py` — creates consistent, timestamped artifact locations
- `src/databricks_genie_migration/auth.py` — manages PAT and Entra ID authentication

## 🚀 Quick Start

### 1. Prerequisites

- Python **3.12 or newer**
- [uv](https://docs.astral.sh/uv/) for project environment management
- Access to the source and target Databricks workspaces
- A SQL Warehouse ID in the target workspace
- One of the following authentication methods:
  - A PAT for each workspace, or
  - A Microsoft Entra ID service principal for each workspace

### 2. Clone and Set Up

```bash
git clone <repository-url>
cd Databricks-Genie-Migration-main

uv sync
```

**Windows PowerShell:**

```powershell
uv sync
```

### 3. Create the Environment File

Create a `.env` file in the project root:

```bash
cp /dev/null .env
```

> On Windows, create `.env` manually in VS Code or File Explorer.

## ⚙️ Configuration

### PAT Authentication

```dotenv
AUTH_TYPE=pat

SOURCE_HOST=https://<source-workspace>.cloud.databricks.com
SOURCE_TOKEN=<source-pat>
SOURCE_SPACE_ID=<32-character-source-space-id>
SOURCE_CATALOG=<source-catalog>

TARGET_HOST=https://<target-workspace>.cloud.databricks.com
TARGET_TOKEN=<target-pat>
TARGET_WAREHOUSE_ID=<target-warehouse-id>
TARGET_CATALOG=<target-catalog>

# Optional for the first deployment
TARGET_SPACE_ID=

SCHEMA_MAP=source_schema:target_schema,another_source_schema:another_target_schema
TARGET_PARENT_PATH=/Workspace/eltl/Genie/UAT
TITLE_SUFFIX=
OUT_DIR=./artifacts
```

### Microsoft Entra ID Service Principal Authentication

```dotenv
AUTH_TYPE=spn
AZURE_TENANT_ID=<entra-tenant-id>

SOURCE_HOST=https://<source-workspace>.cloud.databricks.com
SOURCE_CLIENT_ID=<source-service-principal-client-id>
SOURCE_CLIENT_SECRET=<source-service-principal-secret>
SOURCE_SPACE_ID=<32-character-source-space-id>
SOURCE_CATALOG=<source-catalog>

TARGET_HOST=https://<target-workspace>.cloud.databricks.com
TARGET_CLIENT_ID=<target-service-principal-client-id>
TARGET_CLIENT_SECRET=<target-service-principal-secret>
TARGET_WAREHOUSE_ID=<target-warehouse-id>
TARGET_CATALOG=<target-catalog>

TARGET_SPACE_ID=
SCHEMA_MAP=source_schema:target_schema
TARGET_PARENT_PATH=/Workspace/eltl/Genie/UAT
TITLE_SUFFIX=
OUT_DIR=./artifacts
```

### Configuration Reference

| Variable | Required | Description |
|---|:---:|---|
| `AUTH_TYPE` | Yes | `pat` or `spn`; defaults to `pat` |
| `AZURE_TENANT_ID` | SPN | Microsoft Entra tenant ID |
| `SOURCE_HOST` | Yes | Source Databricks workspace URL |
| `SOURCE_TOKEN` | PAT | Source workspace personal access token |
| `SOURCE_CLIENT_ID` | SPN | Source workspace service principal client ID |
| `SOURCE_CLIENT_SECRET` | SPN | Source workspace service principal secret |
| `SOURCE_SPACE_ID` | Yes | 32-character ID of the source Genie Space |
| `SOURCE_CATALOG` | Yes | Source Unity Catalog catalog name |
| `TARGET_HOST` | Yes | Target Databricks workspace URL |
| `TARGET_TOKEN` | PAT | Target workspace personal access token |
| `TARGET_CLIENT_ID` | SPN | Target workspace service principal client ID |
| `TARGET_CLIENT_SECRET` | SPN | Target workspace service principal secret |
| `TARGET_WAREHOUSE_ID` | Yes | SQL Warehouse ID used in the target workspace |
| `TARGET_CATALOG` | Yes | Target Unity Catalog catalog name |
| `TARGET_SPACE_ID` | No | Existing target Space ID; leave blank to create a new Space |
| `SCHEMA_MAP` | No | Comma-separated mappings in `source:target` format |
| `TARGET_PARENT_PATH` | No | Target workspace folder; defaults to `/Workspace/eltl/Genie/UAT` |
| `TITLE_SUFFIX` | No | Optional suffix appended to the promoted Space title |
| `OUT_DIR` | No | Artifact directory; defaults to `./artifacts` |

## ▶️ Running the Migration

Run the complete promotion pipeline:

```bash
uv run databricks-genie-migration
```

The pipeline will:

1. Load and validate `.env`
2. Export the source Genie Space
3. Transform catalog, schema, SQL, and metadata references
4. Create or update the target Genie Space
5. Print the target Space ID and write deployment artifacts

### Update an Existing Space

After the first successful deployment:

1. Copy the new target Space ID printed by the tool.
2. Set `TARGET_SPACE_ID` in `.env`.
3. Run `uv run databricks-genie-migration` again.

Subsequent runs update the existing target Space instead of creating duplicates.

## 📁 Artifact Layout

Artifacts are grouped by run date and source Genie title.

```text
artifacts/
└── 28-11-2026/
    └── Sales Genie/
        ├── Sales Genie_153012_source.json
        ├── Sales Genie_153012_target.json
        ├── Sales Genie_153012_deploy_result.json
        └── Sales Genie_170544_source.json
```

- Date folders use `DD-MM-YYYY`
- Folder names are derived from the source Space title
- Timestamps use `HHMMSS`
- `source.json` contains the exported representation
- `target.json` contains the transformed representation
- `deploy_result.json` contains the target API response

## 🔐 Required Permissions

### Personal Access Token

The authenticated identity needs:

- `CAN_USE` on the source Space or workspace resources required for export
- `CAN_MANAGE` on the target Space or sufficient deployment privileges
- `USE CATALOG`, `USE SCHEMA`, and `SELECT` on target catalog objects
- `CAN_USE` on the target SQL Warehouse
- Write access to `TARGET_PARENT_PATH`

### Service Principal

Add each service principal to its respective workspace and assign the equivalent permissions above.

> With `AUTH_TYPE=spn`, the source and target identities may be the same service principal or separate principals.

## 🧰 Utility Modules

```text
src/databricks_genie_migration/main.py               Pipeline entry point
src/databricks_genie_migration/config.py             Environment loading and validation
src/databricks_genie_migration/auth.py                PAT and Entra OAuth authentication
src/databricks_genie_migration/pipeline/export_space.py   Export from source workspace
src/databricks_genie_migration/pipeline/transform_space.py Catalog and schema transformations
src/databricks_genie_migration/pipeline/deploy_space.py Create or update target deployment
src/databricks_genie_migration/artifact_paths.py      Timestamped artifact path management
scripts/fix_serialized_space.py                       Serialized payload repair utility
```

## 🛠️ Troubleshooting

| Error | Likely Cause | Resolution |
|---|---|---|
| `401 Unauthorized` | PAT is expired or invalid | Verify and regenerate the workspace PAT |
| `403 User not authorized` | Identity lacks workspace or resource access | Add the user/SPN and verify permissions |
| `SPN token request failed` | Tenant or SPN credentials are incorrect | Check tenant ID, client ID, secret, and token permissions |
| `404 Not Found` | Source Space ID or endpoint is incorrect | Confirm the 32-character ID and workspace host |
| `ModuleNotFoundError` | Dependencies or environment are missing | Run `uv sync` before running the CLI |
| `Required environment variable is missing` | `.env` value is absent or empty | Add the missing variable and retry |

### Useful Checks

```bash
# Verify Python
python --version

# Verify virtual environment
which python

# Verify dependencies
pip show requests python-dotenv

# Verify the configured target credentials without running deployment
python -c "from config import load_config; print(load_config())"
```

## 🔒 Security

- Never commit `.env` or credential files
- Rotate PATs and service principal secrets regularly
- Use the least-privilege permissions required for export and deployment
- Review generated artifacts before sharing because they may contain workspace metadata

## License

License information is not currently specified in this repository. Add a `LICENSE` file before distributing the project publicly.

---

<div align="center">

Built for Databricks Genie migration and environment promotion.

</div>