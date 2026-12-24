# MediBridge — Fabric Bronze Ingestion

**Project:** MediBridge  
**Environment:** Development / Fabric Trial  
**Document status:** Initial implementation record  
**Last updated:** 17 December 2026  
**Implementation status:** Bronze snapshot ingestion and pipeline orchestration verified

---

## 1. Business objective

Establish the first managed data-ingestion path for the MediBridge healthcare analytics platform using Microsoft Fabric. This exercise demonstrates how to land an external healthcare reference dataset in OneLake, inspect and validate it, prepare a raw Bronze representation, persist it as a managed Delta table, and orchestrate the notebook through Data Factory.

This is a development implementation using public hospital reference data. It is not a live hospital integration and does not contain patient-level clinical records.

## 2. Source dataset

| Property | Value |
|---|---|
| Provider | Centers for Medicare & Medicaid Services (CMS), United States |
| Dataset | Hospital General Information |
| Local source filename | `Hospital_General_Information_2.csv` |
| Geography | United States |
| Source format | CSV |
| Source records observed | 5,435 |
| Source columns observed | 38 |
| Data category | Hospital/facility reference and quality-measure information |
| Landing location | `Files/bronze/cms_us_hospitals/` |

The file was downloaded from the CMS Provider Data Catalog and uploaded through the Fabric Lakehouse interface. The source CSV remains in the Bronze Files area as the original landing copy.

**Source caveat:** This dataset is a US hospital reference dataset. It is being used to practise facility/reference-data engineering; it is not Kenyan hospital operational data and is not a substitute for a live facility registry.

## 3. Fabric resources and architecture

| Component | Name / value |
|---|---|
| Workspace | `MediBridge-Dev` |
| Lakehouse | `MediBridgeLH` |
| Default notebook Lakehouse | `MediBridgeLH` |
| Bronze landing folder | `Files/bronze/cms_us_hospitals/` |
| Notebook | `nb_medi_bridge_bronze_ingestion` |
| Data Factory pipeline | `pl_mediabridge_bronze_ingestion` |
| Notebook activity | `run_bronze_ingestion_notebook` |
| Managed Delta table | `dbo.bronze_cms_hospitals` |

### High-level flow

```text
CMS Hospital General Information CSV
              |
              v
Fabric Lakehouse Files
Files/bronze/cms_us_hospitals/
              |
              v
PySpark notebook
nb_medi_bridge_bronze_ingestion
              |
              |-- read CSV with header enabled
              |-- disable automatic schema inference
              |-- normalize column names
              |-- add ingestion metadata
              |-- write managed Delta table
              v
MediBridgeLH / dbo.bronze_cms_hospitals
              ^
              |
Fabric Data Factory pipeline
pl_mediabridge_bronze_ingestion
```

## 4. Ingestion and preparation logic

The notebook reads the CSV from the default Lakehouse using the relative path:

```text
Files/bronze/cms_us_hospitals/Hospital_General_Information_2.csv
```

The CSV reader is configured with:

- `header = true` so the first row supplies the column names.
- `inferSchema = false` so Spark does not automatically convert source values to numeric/date types.
- `mode = PERMISSIVE` for the initial read.

The initial source has 38 columns. The notebook normalizes column names to lowercase `snake_case`, checks that normalization has not caused duplicate column names, and adds three technical metadata columns:

| Metadata column | Value / purpose |
|---|---|
| `source_system` | `CMS` |
| `source_file_name` | `Hospital_General_Information_2.csv` |
| `ingestion_timestamp` | Spark timestamp at ingestion time |

This produces a 41-column DataFrame. Source values are retained as strings in this initial Bronze load. This protects identifier-like values such as facility IDs and ZIP codes from unintended numeric conversion. Type standardization and interpretation of missing or unavailable values are deferred to a later transformation layer.

## 5. Data-quality checks and results

The source was profiled before writing the managed table.

| Check | Observed result | Assessment |
|---|---:|---|
| Source record count | 5,435 | Recorded |
| Source column count | 38 | Recorded |
| Distinct facility IDs | 5,435 | Pass |
| Missing/blank facility IDs | 0 | Pass |
| Prepared DataFrame column count | 41 | Pass |
| Persisted table record count | 5,435 | Pass |
| Persisted table column count | 41 | Pass |
| `facility_id` data type | `string` | Pass |
| Persisted `source_system` distinct value | `CMS` | Pass |

The equality of total rows and distinct facility IDs, together with zero missing IDs, establishes that facility IDs are present and unique in this source snapshot. It does not establish that all other fields are complete or valid; broader Silver-layer quality rules remain future work.

## 6. Bronze Delta table

The notebook writes the prepared DataFrame as a managed Delta table:

```text
bronze_cms_hospitals
```

The table was read back from the Lakehouse after the write and verified independently. Fabric reported the fully qualified table name:

```text
`MediBridge-Dev`.`MediBridgeLH`.`dbo`.`bronze_cms_hospitals`
```

Observed storage metadata at verification:

| Property | Value |
|---|---:|
| Format | Delta |
| Data files | 1 |
| Size | 408,517 bytes |

The original CSV in the Files landing folder was not replaced by the managed table write.

## 7. Data Factory orchestration and execution evidence

The pipeline `pl_mediabridge_bronze_ingestion` contains one Notebook activity:

```text
run_bronze_ingestion_notebook
```

The activity is configured to execute `nb_medi_bridge_bronze_ingestion` in workspace `MediBridge-Dev`.

### Recorded successful run

| Property | Observed value |
|---|---|
| Pipeline status | `Succeeded` |
| Pipeline start | 17 December 2026, 3:28:40 PM (local display) |
| Pipeline end | 17 December 2026, 3:30:03 PM (local display) |
| Notebook activity status | `Succeeded` |
| Notebook activity duration | 1 minute 12 seconds |
| Reported error | None |
| Pipeline run ID | `9e71d8ea-ad5c-4923-b8b2-027e9a6e522` |
| Notebook run ID | `2d9cb471-8745-476a-a06e-860c24a76cf0` |
| Notebook execution duration in activity output | 64 seconds |

A post-pipeline verification read the persisted Delta table and returned:

```text
total_rows,unique_facilities,missing_facility_ids
5435,5435,0
```

The final schema check returned:

```text
Columns: 41
Facility ID type: string
Source system: [Row(source_system='CMS')]
```

This separates orchestration evidence (the pipeline and activity succeeded) from data validation evidence (the persisted table still contains the expected records and identifiers).

## 8. Operational runbook

### Run the ingestion manually

1. Open the `MediBridge-Dev` workspace.
2. Open `MediBridgeLH` and confirm the source CSV exists under `Files/bronze/cms_us_hospitals/`.
3. Open `nb_medi_bridge_bronze_ingestion`.
4. Confirm `MediBridgeLH` is attached and set as the notebook's default Lakehouse.
5. Start a fresh Spark session after changing the default Lakehouse.
6. Execute the notebook cells in order.
7. Verify the managed table with `spark.table("bronze_cms_hospitals")` and the quality checks in this document.

### Run through Data Factory

1. Open `pl_mediabridge_bronze_ingestion`.
2. Confirm the Notebook activity points to workspace `MediBridge-Dev` and notebook `nb_medi_bridge_bronze_ingestion`.
3. Save the pipeline.
4. Select **Run** for an on-demand execution.
5. Inspect the pipeline Output / Run history.
6. Open the Notebook activity details and review status, duration, inputs, outputs and any error information.
7. Re-run the post-pipeline table and quality checks. Do not rely on a green pipeline status alone as proof of data correctness.

## 9. Troubleshooting notes

### OneLake path returned HTTP 400 during the initial notebook read

The first Spark read used the default-Lakehouse path but failed while OneLake attempted to resolve the file path. The notebook's Lakehouse attachment/default setting was reviewed; `MediBridgeLH` was pinned as the default and the Spark session was restarted. The subsequent read and table creation succeeded.

When this issue recurs, check:

1. The intended Lakehouse is attached to the notebook.
2. The intended Lakehouse is pinned as the default.
3. The Spark session was restarted after changing the default Lakehouse.
4. The file exists at the exact path and filename under Lakehouse Files.
5. The user has permission to access the workspace and Lakehouse.

### Pipeline activity fails

1. Open pipeline Run history and select the failed run.
2. Open the failed Notebook activity and inspect its error and output details.
3. Open the notebook and test the source path and Lakehouse attachment.
4. Check that the source CSV is still present and readable.
5. Execute the notebook in a controlled manual run to isolate notebook errors from orchestration configuration.
6. After correction, rerun the pipeline and repeat the persisted-table validation.

## 10. Limitations and production considerations

- **Overwrite behaviour:** The current notebook uses Delta `mode("overwrite")`. This is intentional for a controlled, single-snapshot training load. It is not yet a production-safe recurring ingestion strategy.
- **No incremental loading:** Watermarks, change detection, snapshot history and incremental merge logic have not been implemented.
- **No automated schedule:** The pipeline was run on demand. No recurring trigger is configured.
- **Quality coverage:** Facility ID presence and uniqueness were tested. Additional checks are needed for data types, domain values, null patterns, rating values, measure counts and cross-field consistency.
- **Source fidelity:** Bronze values are kept as strings initially. Business-aware casting and treatment of blanks / `Not Available` values belong in a later layer.
- **Source scope:** The CMS dataset is US hospital reference data, not patient-level data or a live Kenyan facility feed.
- **Operations:** Alerting, notifications, automated retries, dead-letter/quarantine handling, capacity monitoring and cost dashboards are not yet implemented.

Before recurring or production use, redesign the load strategy to preserve prior snapshots or perform controlled incremental/merge operations, define idempotency and recovery behaviour, add broader quality gates, and validate capacity/cost requirements.

## 11. Next engineering steps

1. Add automated checks for required columns, expected types, missing values and domain constraints.
2. Design a Silver transformation with explicit casting and standardized handling of blank and `Not Available` values.
3. Introduce a controlled snapshot or incremental ingestion pattern; remove the assumption that overwrite is safe for recurring production use.
4. Add pipeline failure handling, retries where appropriate, alerting and operational logging.
5. Add monitoring for freshness, record counts, run duration and Fabric capacity consumption.
6. Capture architecture and run evidence in version control and review changes through normal Git workflows.

---

**Evidence note:** This document records the implementation and outputs reported during the Day 1 practical session on 17 December 2026. It does not claim that the pipeline is deployed as a live production service or that untested failure scenarios have passed.