# MediBridge — Hospital Quality Analytics on Microsoft Fabric

**Project status:** Completed development implementation; final project validation closed 23 December 2026.  
**Platform:** Microsoft Fabric (trial environment).  
**Workspace:** `MediBridge-Dev` · **Lakehouse:** `MediBridgeLH`.  
**Source:** CMS US Hospital General Information public dataset.

## Project overview

MediBridge takes a public hospital reference-data snapshot through Bronze, Silver and Gold Delta layers, validates the analytical model, and presents hospital-quality measures through Power BI.

The source is public US facility and quality-reference information. It is **not** patient-level clinical data, a live hospital integration, or Kenyan hospital statistics.

## Verified implementation

| Layer / outcome | Evidence |
|---|---|
| Source | 5,435 CMS hospital records; 38 source columns |
| Bronze | `dbo.bronze_cms_hospitals`: 5,435 rows, 41 columns including ingestion metadata |
| Silver | `dbo.silver_cms_hospitals`: 5,435 rows, 43 columns |
| CMS footnotes | 32 official references; 10,285 hospital-footnote events; 0 unmapped events |
| Overall rating | 3,166 AVAILABLE; 2,269 NOT_AVAILABLE; 0 invalid status values in the verified snapshot |
| Gold dimension | `dbo.gold_dim_hospital`: 5,435 rows, 15 columns |
| Gold fact | `dbo.gold_fact_hospital_quality`: 5,435 rows, 39 columns |
| Geography aggregate | `dbo.gold_agg_hospital_state`: 56 geographical groups, 11 columns |
| Gold quality gate | Six rules, GQ-001–GQ-006; all six persisted as PASS |
| Reporting | Power BI hospital-quality report built from the Gold analytical model |

The 56 aggregate rows are geographical codes, including US states, Washington, DC and territories/insular areas. They must not be described as 56 states.

## Architecture

`CMS CSV → OneLake landing → Bronze Delta → Silver Delta → Gold dimension / fact / geography aggregate → Gold quality gate → Power BI`

See [the architecture diagram](../../assets/architecture/medibridge-fabric.svg).

## Engineering decisions

- Keep identifiers as strings during raw ingestion to protect facility IDs and ZIP codes.
- Add source-system, source-file and ingestion-timestamp metadata.
- Distinguish unavailable measurements from numeric zero.
- Separate descriptive hospital attributes from quality measurements and state the grain of each table.
- Reconcile keys, measures and geographical aggregates instead of treating a successful write as proof of correctness.
- Persist quality results with run and rule identifiers for traceability.
- Use temporary data for negative tests to avoid changing persisted Gold outputs.

## Evidence and handover documents

- [Final project closeout](evidence/final_closeout.md)
- [Bronze ingestion and operational runbook](evidence/fabric_bronze_ingestion.md)
- [Gold modelling and reconciliation](evidence/fabric_gold_layer_modeling.md)
- [Automated Gold quality gate](evidence/fabric_gold_quality_gate.md)

## Boundaries and deferred work

This is a completed development/trial implementation, not a production service with an SLA.

- The solution uses a single CMS snapshot. Historical snapshots, CDC and incremental/merge ingestion have not been implemented.
- Controlled overwrite was used for development snapshots; recurring production ingestion needs an idempotent incremental or versioned-snapshot design.
- Fabric trial capacity intermittently returned HTTP 430 throttling responses. The practical workaround was to reduce concurrent Spark activity, isolate execution and retry; this is an environment constraint, not a source-data defect.
- Automated email/Teams notifications were deliberately deferred and are not a project closeout blocker.
- Enterprise security certification, production alerting, a costed production deployment and continuous service operation are not claimed.
- The Fabric workspace and Power BI report are environment-native; this publication does not imply that a continuously running Fabric capacity or scheduled production service is active.

## GitHub publication boundary

This folder currently publishes the **portfolio case study, architecture diagram and verified technical evidence**. The implementation assets also exist in the Fabric workspace: `nb_medi_bridge_bronze_ingestion`, `nb_mediabridge_cms_data_quality`, `nb_mediabridge_gold_quality_gate`, and the Data Factory pipeline `pl_mediabridge_bronze_ingestion`. Their exported notebook files and pipeline definition JSON have not yet been added to this GitHub folder. Exporting and committing those existing assets, together with the available Power BI report export, is the remaining repository-packaging step; it is not additional project development.

## Data privacy

Only the public CMS hospital reference dataset is described here. No patient-level records or private clinical information are included.
