# MediBridge — Day 6: Automated Gold Quality Gate

**Date:** 22 December 2026  
**Platform:** Microsoft Fabric  
**Workspace:** `MediBridge-Dev`  
**Lakehouse:** `MediBridgeLH`  
**Notebook:** `nb_mediabridge_gold_quality_gate`  
**Status:** Implementation, validation and audit persistence verified

## 1. Business objective

Implement an automated quality-validation framework for the MediBridge Gold analytical layer.

The framework validates dimensional integrity, fact-table uniqueness, business key completeness, metric status classifications and geographical reporting consistency.

The objective is to prevent unreliable analytical data from reaching business users and provide traceable execution evidence.

## 2. Gold datasets

Three existing Gold Delta tables were used:

| Table | Records | Columns |
|---|---:|---:|
| `gold_dim_hospital` | 5,435 | 15 |
| `gold_fact_hospital_quality` | 5,435 | 39 |
| `gold_agg_hospital_state` | 56 | 11 |

The fact table contains 14 metric-status columns.

No Gold source tables were modified during validation or synthetic failure testing.

## 3. Implemented validation rules

| Rule | Description | Expected failures |
|---|---|---:|
| GQ-001 | Dimension facility ID uniqueness | 0 |
| GQ-002 | Fact facility ID uniqueness | 0 |
| GQ-003 | Fact-to-dimension referential integrity | 0 |
| GQ-004 | Gold facility ID completeness | 0 |
| GQ-005 | Metric status classification | 0 |
| GQ-006 | Geographical aggregate reconciliation | 0 |

All six rules were independently implemented and executed using PySpark.

### Metric status validation

Fourteen status columns were checked against the approved classifications:

- `AVAILABLE`
- `NOT_AVAILABLE`
- `MISSING`
- `INVALID`

All 14 columns were present. No NULL or unexpected classifications were found in the verified snapshot.

### Geographical reconciliation

The fact and dimension tables were independently aggregated and compared against the Gold geographical table.

Verified results:

- 56 geographical groups.
- 5,435 hospitals.
- 3,166 available overall ratings.
- 2,269 unavailable overall ratings.
- Zero mismatched geographical groups.
- Zero duplicate Gold geographical groups.

Average ratings were compared at two decimal places to match the Gold reporting precision.

## 4. Audit architecture

Created the Delta audit table:

`dbo.dq_gold_quality_gate`

Audit columns:

| Column | Purpose |
|---|---|
| `rule_id` | Unique validation rule |
| `check_name` | Validation description |
| `failed_records` | Number of failures |
| `severity` | BLOCKING or WARNING |
| `status` | PASS or FAIL |
| `run_id` | Execution identifier |
| `checked_at` | Execution timestamp |

The audit process uses Delta MERGE with the combination of `run_id` and `rule_id` as its matching key.

This supports repeatable execution without duplicating a rule within the same run.

## 5. Verified execution evidence

Fresh execution ID:

`e741a036-9113-4d9b-bd61-2bf8ffb81d98`

Verified persisted results:

| Rule | Failed records | Status |
|---|---:|---|
| GQ-001 | 0 | PASS |
| GQ-002 | 0 | PASS |
| GQ-003 | 0 | PASS |
| GQ-004 | 0 | PASS |
| GQ-005 | 0 | PASS |
| GQ-006 | 0 | PASS |

Six unique audit records were independently read back from the persisted Delta table.

## 6. Failure testing

The quality-gate function was tested with controlled synthetic scenarios.

| Test | Observed behaviour |
|---|---|
| Synthetic blocking failure | Execution stopped |
| Synthetic warning | Execution continued with warning |
| Synthetic duplicate facility ID | Duplicate detected |
| Blocking response to duplicate | Execution stopped |
| Original Gold dimension | 5,435 rows, zero duplicates |

The synthetic duplicate was created in a temporary DataFrame. No persisted Gold data was corrupted.

## 7. Engineering decisions

1. Existing CMS source-quality audit records were preserved separately from Gold quality records.
2. Gold validation was implemented in a separate Fabric notebook.
3. Validation results use an explicit audit schema.
4. Delta MERGE uses a run-specific rule key to support idempotent persistence.
5. Blocking failures raise an exception, while warnings allow execution to continue.
6. Average-rating reconciliation respects the two-decimal reporting precision.
7. Controlled failure tests use temporary data rather than changing persisted Gold tables.

## 8. Current limitations

- The Gold quality gate has been implemented and tested in the notebook.
- Integration into the Data Factory orchestration pipeline remains outstanding.
- Automated scheduling and notifications have not yet been configured.
- Historical snapshot validation and incremental ingestion remain future engineering considerations.
- The current metric status test validates classification vocabulary and schema coverage; additional metric-value-to-status consistency rules can be added later.

A successful notebook quality-gate execution must not be confused with a fully orchestrated production pipeline.

## 9. Day 6 completion record

| Deliverable | Status |
|---|---|
| Gold baseline verification | Complete |
| Six automated validation rules | Complete |
| Fourteen metric status validations | Complete |
| Fifty-six geographical reconciliations | Complete |
| Delta audit table | Persisted and verified |
| Blocking failure behaviour | Tested successfully |
| Warning behaviour | Tested successfully |
| Synthetic duplicate scenario | Tested successfully |
| Original Gold data preservation | Verified |
| Fresh six-rule audit execution | Complete |
| Technical documentation | Saved to repository after local placement |

**Day 6 outcome:** MediBridge now has an independently executable Gold quality-validation notebook with six validation rules, blocking and warning behaviour, controlled failure testing and persisted Delta audit evidence.