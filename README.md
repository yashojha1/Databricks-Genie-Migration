# Genie Space Promotion: Quick Start Guide

This tool automates moving a Databricks **Genie Space** from **Environment A** to **Environment B**. It automatically updates your Catalogs, Schemas, and SQL queries so they work in the new environment instantly.

---

## 1. Prerequisites

- **Python 3.8+** installed
- **VS Code** with the Python Extension
- **Databricks Tokens:** One for your DEV workspace and one for UAT
- **Permissions:** `CAN_USE` in DEV and `CAN_MANAGE` in UAT

---

## 2. One-Time Setup

Open your terminal in the project folder and run the following commands.

### Step 2.1 — Create a Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Mac/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### Step 2.2 — Install Requirements & Config

```bash
# Install dependencies
pip install -r requirements.txt

# Create your private .env file from the template
cp .env.example .env
```

---

## 3. Configure Your `.env`

Open the new `.env` file in VS Code and fill in these key values:

| **Section** | **Field**          | **Description**                                      |
|-------------|--------------------|----------------------------------------------------- |
| **DEV**     | `DEV_SPACE_ID`     | Get this from the URL of your Genie Space in DEV.    |
|             | `DEV_CATALOG`      | The name of your source Catalog (e.g., `main_dev`).  |
| **UAT**     | `UAT_WAREHOUSE_ID` | The ID of the SQL Warehouse Genie will use in UAT.   |
|             | `UAT_CATALOG`      | The name of your target Catalog (e.g., `main_uat`).  |
| **Mapping** | `SCHEMA_MAP`       | Map schemas like this: `dev_schema:uat_schema`.      |

> **Note:** Leave `UAT_SPACE_ID` blank for your very first run.

---

## 4. Run the Promotion

Run the main script from your terminal:

```bash
python main.py
```

### What the pipeline does

1. **Export** — Grabs the Genie Space JSON from the DEV workspace.
2. **Transform** — Replaces all DEV references with UAT references in SQL and metadata.
3. **Deploy** — Creates (or updates) the Space in your UAT workspace.

---

## 5. Updates & Subsequent Runs

- **Save the ID:** After the first run, the terminal will print a **New UAT Space ID**.
- **Update `.env`:** Copy that ID into your `.env` file under `UAT_SPACE_ID=`.
- **Sync Changes:** Now, whenever you run `python main.py`, it will update that existing UAT space instead of creating a duplicate.

---

## 🛠 Troubleshooting

| **Error**             | **Fix**                                                                                           |
|-----------------------|---------------------------------------------------------------------------------------------------|
| `401 Unauthorized`    | Your Databricks PAT token is expired or copied incorrectly.                                       |
| `404 Not Found`       | Double-check your `DEV_SPACE_ID` — it should be the 32-character string in the browser URL.       |
| `ModuleNotFoundError` | Ensure you activated your virtual environment (Step 2.1) before running the script.               |