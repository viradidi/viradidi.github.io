# Orders medallion with dbt

A dbt project that models synthetic e-commerce orders through staging, and into marts for reporting. It targets **Azure Databricks** through `dbt-databricks` and runs locally on **DuckDB** for development.

All data is synthetic (customers and orders in `seeds/`).

## Layers

| Layer | Model | What it does |
|---|---|---|
| Seeds | `raw_customers`, `raw_orders` | Synthetic source extracts, including a re-delivered order and a mixed-case status |
| Staging | `stg_orders` | Deduplicates re-delivered orders (keeps the latest `loaded_at`), normalises status, casts types |
| Staging | `stg_customers` | Trims names, standardises country codes, casts dates |
| Marts | `fct_orders` | One row per order; recognised revenue counts completed orders only |
| Marts | `dim_customers` | Customer dimension |
| Marts | `mart_monthly_revenue` | Monthly order count, active customers and recognised revenue |

## Tests

- Schema tests in `models/*/schema.yml`: `unique`, `not_null`, `accepted_values` and `relationships`.
- A singular test, `tests/assert_no_negative_amounts.sql`.

## Run it

```bash
pip install dbt-duckdb            # local target
cp profiles.yml.example ~/.dbt/profiles.yml
dbt seed
dbt build                          # models and tests
```

For Databricks, install `dbt-databricks`, set `DBT_DATABRICKS_HOST`, `DBT_DATABRICKS_HTTP_PATH`, `DBT_DATABRICKS_TOKEN` and `DBT_DATABRICKS_CATALOG` in your environment, then run `dbt build --target databricks`. Secrets stay in environment variables and are never committed.

## Verification status

- **Checked:** the model SQL and the main tests were run against SQLite with `scripts/check_sqlite.py`. All 12 checks pass, including deduplication, status normalisation, recognised revenue and the monthly totals, which match a hand calculation.
- **Not yet checked:** `dbt build` itself has not been run in this repo. Run it on DuckDB or Databricks before treating the project as complete.
