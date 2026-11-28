<div align="center">

# Databricks Genie Migration

**Promote, transform, and deploy Databricks Genie Spaces across workspaces.**

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Databricks](https://img.shields.io/badge/Databricks-REST%20API-FF3621?logo=databricks&logoColor=white)](https://docs.databricks.com/api/workspace/introduction)
[![Microsoft Entra ID](https://img.shields.io/badge/Microsoft-Entra%20ID-0078D4?logo=microsoft&logoColor=white)](https://learn.microsoft.com/entra/identity/)
[![uv](https://img.shields.io/badge/Dependency-uv-DE5FE9?logo=uv&logoColor=white)](https://docs.astral.sh/uv/)

[Features](#features) • [Quick Start](#quick-start) • [Configuration](#configuration) • [Migration Flow](#migration-flow) • [Troubleshooting](#troubleshooting)

</div>

---

## Overview

**Databricks Genie Migration** automates the promotion of a Genie Space from a source workspace to a target workspace.

The tool exports the serialized Genie configuration, rewrites Unity Catalog and schema references, transforms embedded SQL, creates the target workspace folder when required, and creates or updates the target Genie Space through the Databricks REST API.

## Features

| Feature | Description |
|---|---|
| **Three-stage pipeline** | Exports, transforms, and deploys the Genie Space |
| **Dual authentication** | Supports Databricks PAT and Microsoft Entra ID service principals |
| **Catalog transformation** | Replaces source catalog references with target catalog references |
| **Schema mapping** | Converts source schema names to target schema names |
| **SQL transformation** | Updates catalog names inside serialized SQL and benchmark content |
| **Create or update** | Creates a new target space or updates an existing `TARGET_SPACE_ID` |
| **Timestamped artifacts** | Saves source, target, and deployment JSON without overwriting prior runs |

## Table of Contents

- [Requirements](#requirements)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Running the Migration](#running-the-migration)
- [Migration Flow](#migration-flow)
- [Subsequent Runs](#subsequent-runs)
- [Artifact Layout](#artifact-layout)
- [Project Structure](#project-structure)
- [Utility Script](#utility-script)
- [Troubleshooting](#troubleshooting)
- [Security](#security)

## Requirements

- **Python 3.12+**
- Access to a source and target Databricks workspace
- Source workspace permission: `CAN_USE`
- Target workspace permission: `CAN_MANAGE`
- Target access to the configured catalog, schemas, SQL warehouse, and parent workspace folder

### Authentication Options

| Method | Credentials |
|---|---|
| **PAT** | Source and target personal access tokens |
| **SPN** | Microsoft Entra tenant ID plus source and target client credentials |

## Quick Start

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
cp .env.example .env
```

### Windows

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
Copy-Item .env.example .env
```

### Using uv

```bash
uv sync
cp .env.example .env
```

## Configuration

Open `.env` and provide values for your source and target environments.

> [!WARNING]
> Never commit `.env`. It can contain personal access tokens or service-principal secrets.

### Authentication

| Variable | Required | Description |
|---|---:|---|
| `AUTH_TYPE` | Yes | Authentication mode: `pat` or `spn` |
| `AZURE_TENANT_ID` | SPN only | Microsoft Entra tenant ID shared by both service principals |

### Source Workspace

| Variable | Required | Description |
|---|---:|---|
| `SOURCE_HOST` | Yes | Source Databricks workspace URL |
| `SOURCE_TOKEN` | PAT only | Source personal access token |
| `SOURCE_CLIENT_ID` | SPN only | Source service-principal client ID |
| `SOURCE_CLIENT_SECRET` | SPN only | Source service-principal client secret |
| `SOURCE_SPACE_ID` | Yes | ID of the source Genie Space |
| `SOURCE_CATALOG` | Yes | Source Unity Catalog name |

### Target Workspace

| Variable | Required | Description |
|---|---:|---|
| `TARGET_HOST` | Yes | Target Databricks workspace URL |
| `TARGET_TOKEN` | PAT only | Target personal access token |
| `TARGET_CLIENT_ID` | SPN only | Target service-principal client ID |
| `TARGET_CLIENT_SECRET` | SPN only | Target service-principal client secret |
| `TARGET_WAREHOUSE_ID` | Yes | Target SQL warehouse ID |
| `TARGET_CATALOG` | Yes | Target Unity Catalog name |
| `TARGET_SPACE_ID` | No | Existing target Genie Space ID; leave blank to create a new space |
| `TARGET_PARENT_PATH` | No | Workspace folder used when creating a new space |
| `TITLE_SUFFIX` | No | Optional suffix added to the deployed title |

### Mapping and Output

| Variable | Required | Description |
|---|---:|---|
| `SCHEMA_MAP` | No | Comma-separated source-to-target schema mappings |
| `OUT_DIR` | No | Artifact directory; defaults to `./artifacts` |

```dotenv
AUTH_TYPE=pat

SOURCE_HOST=https://source-workspace.cloud.databricks.com
SOURCE_TOKEN=
SOURCE_SPACE_ID=
SOURCE_CATALOG=main_dev

TARGET_HOST=https://target-workspace.cloud.databricks.com
TARGET_TOKEN=
TARGET_WAREHOUSE_ID=
TARGET_CATALOG=main_uat
TARGET_SPACE_ID=
TARGET_PARENT_PATH=/Workspace/Users/example@company.com/genie

SCHEMA_MAP=dev_schema:uat_schema
OUT_DIR=./artifacts
```

For service-principal authentication, set `AUTH_TYPE=spn` and configure `AZURE_TENANT_ID` plus source and target client credentials.

## Running the Migration

With the virtual environment activated:

```bash
databricks-genie-migration
```

The console will display the selected authentication method, source and target workspaces, catalog mapping, and deployment mode.

## Migration Flow

```mermaid
flowchart TD
    A([.env Configuration]) --> B{Authentication Mode}

    B -->|PAT| C[Load Source and Target PATs]
    B -->|SPN| D[Request Microsoft Entra ID Tokens]

    C --> E[Load and Validate Configuration]
    D --> E

    E --> F[Export Genie Space]
    F --> G[GET /api/2.0/genie/spaces/space-id]
    G --> H[(Save *_source.json)]

    H --> I[Transform Serialized Space]
    I --> J[Rewrite Source Catalog]
    I --> K[Apply Schema Mapping]
    I --> L[Rewrite SQL and Benchmarks]

    J --> M[Build Target Payload]
    K --> M
    L --> M
    M --> N[(Save *_target.json)]

    N --> O{TARGET_SPACE_ID set?}
    O -->|Yes| P[PATCH Existing Genie Space]
    O -->|No| Q[Create Target Workspace Folder]
    Q --> R[POST Create Genie Space]

    P --> S[Handle Databricks API Response]
    R --> S
    S --> T[(Save *_deploy_result.json)]
    T --> U([Migration Complete])

    style A fill:#EEF6FF,stroke:#1F6FEB,color:#000
    style E fill:#FFF4E5,stroke:#FB8500,color:#000
    style H fill:#E7F7EC,stroke:#238636,color:#000
    style N fill:#E7F7EC,stroke:#238636,color:#000
    style T fill:#E7F7EC,stroke:#238636,color:#000
    style U fill:#E7F7EC,stroke:#238636,color:#000
```

### Pipeline Stages

| Stage | Input | Output |
|---|---|---|
| **1. Export** | Source host, space ID, credentials | Raw exported Genie Space JSON |
| **2. Transform** | Source JSON and environment mapping | Target-ready serialized Space JSON |
| **3. Deploy** | Target payload and credentials | New or updated Databricks Genie Space |

## Subsequent Runs

After the first successful deployment:

1. Copy the target **Space ID** printed by the command.
2. Set `TARGET_SPACE_ID` in `.env`.
3. Run `databricks-genie-migration` again.

> [!TIP]
> Once `TARGET_SPACE_ID` is configured, the tool updates the existing target Space instead of creating a duplicate.

## Artifact Layout

Artifacts are grouped by run date and source Genie title:

```text
artifacts/
└── 28-11-2026/
    └── Sales Genie/
        ├── Sales Genie_153012_source.json
        ├── Sales Genie_153012_target.json
        ├── Sales Genie_153012_deploy_result.json
        ├── Sales Genie_170544_source.json
        ├── Sales Genie_170544_target.json
        └── Sales Genie_170544_deploy_result.json
```

- Dates use `DD-MM-YYYY`
- Run timestamps use `HHMMSS`
- Unsafe title characters are replaced with `_`
- Existing runs are not overwritten

## Project Structure

```text
.
├── src/
│   └── databricks_genie_migration/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       ├── auth.py
│       ├── artifact_paths.py
│       └── pipeline/
│           ├── __init__.py
│           ├── export_space.py
│           ├── transform_space.py
│           └── deploy_space.py
├── scripts/
│   └── fix_serialized_space.py
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Utility Script

Repair serialized join specifications in a saved JSON artifact:

```bash
python scripts/fix_serialized_space.py path/to/genie_space.json
```

The script rewrites the supplied file in place and removes `--rt=` annotation lines and empty strings from join SQL.

## Troubleshooting

| Error or symptom | Resolution |
|---|---|
| `401 Unauthorized` | Verify PATs or service-principal tokens and workspace identities |
| `403 User not authorized` | Add the identity to each workspace and grant required permissions |
| `404 Not Found` | Verify `SOURCE_SPACE_ID`, workspace URLs, and API access |
| `SPN token request failed` | Check tenant ID, client ID, client secret, and SPN permissions |
| Required variable is missing | Copy `.env.example` to `.env` and complete required values |
| `ModuleNotFoundError` | Activate `.venv` and run `python -m pip install -e .` |
| Target folder cannot be created | Verify workspace-folder permissions and `TARGET_PARENT_PATH` |

## Security

- `.env` is excluded from Git and must not be committed
- Use `.env.example` as the credential-safe template
- Prefer service principals for production automation
- Restrict service principals to the minimum required Databricks resources
- Rotate credentials immediately if they are exposed