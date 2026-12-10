# Food Orders ETL & ELT Pipeline

A Calibo training project comparing Python/Pandas ETL with MySQL-based ELT.

## Architecture

```mermaid
flowchart LR
 A[CSV] --> B[Pandas extraction]
 B --> C[Python transformation]
 C --> D[MySQL food_orders]
 B --> E[MySQL food_orders_raw]
 E --> F[SQL transformation]
 F --> G[MySQL food_orders_clean]
```

Both approaches remove exact duplicates, check order IDs, normalize categories,
preserve missing financial values with flags, and calculate delivery duration,
order day and hour. The SQL path assumes the supplied dataset's numeric columns
and timestamp format; arbitrary malformed inputs are not supported.

## Setup

Create a MySQL database using `CREATE DATABASE IF NOT EXISTS food_delivery;`.
Use a local training database: runs replace the pipeline output tables.
In PowerShell, from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with your local database credentials. Never commit it.
Place the authorized training dataset at `food_orders.csv` if not included.

```powershell
python main.py
python main2.py
```

ETL writes `food_orders`; ELT writes `food_orders_raw` and `food_orders_clean`.

## Validation

The supplied CSV has 1,010 rows and 14 columns. The Python transformation was
executed and returned 1,000 rows and 22 columns, removing 10 exact duplicates.
No duplicate order IDs remain; delivery durations range from 30 to 119 minutes.
The revised MySQL path has not been executed against a live server.

## Limitations

This is a local batch training pipeline, not a production ingestion system.
Table replacement is destructive and MySQL DDL is not fully transactional.
Dataset redistribution requires permission from its provider.
