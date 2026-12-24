# MediBridge — Day 5: Gold Layer Modelling and Analytics

**Date:** 21 December 2026  
**Project:** MediBridge Healthcare Data Platform  
**Platform:** Microsoft Fabric  
**Workspace:** `MediBridge-Dev`  
**Lakehouse:** `MediBridgeLH`  
**Status:** Implementation and validation complete

## 1. Business objective

Transform the cleansed CMS hospital dataset in the Silver layer into analytics-ready Gold tables.

The business requirement was to provide consistent hospital-level and geographical reporting, including hospital counts, overall ratings, quality-measure availability and state-level comparisons.

## 2. Source data

- Source system: Centers for Medicare & Medicaid Services (CMS).
- Dataset: Hospital General Information.
- Source file: `Hospital_General_Information_2.csv`.
- Source Silver table: `dbo.silver_cms_hospitals`.
- Input records: 5,435.
- Input columns: 43.
- Hospital identifier: `facility_id`.

This is US hospital reference and quality data, not patient-level clinical data.

## 3. Gold architecture

The implementation produced three Delta tables.

### A. Hospital dimension

**Table:** `dbo.gold_dim_hospital`

Purpose: Provide descriptive information about each hospital.

- Records: 5,435.
- Columns: 15.
- Grain: One row per hospital.
- Business key: `facility_id`.

Attributes include hospital name, address, city, state, ZIP code, county, hospital type, ownership, emergency services and source metadata.

String attributes were trimmed to standardize whitespace. Facility identifiers were retained as strings to preserve leading zeros.

### B. Hospital quality fact

**Table:** `dbo.gold_fact_hospital_quality`

Purpose: Store hospital quality measurements and their availability information.

- Records: 5,435.
- Columns: 39.
- Grain: One record per hospital in the current CMS snapshot.
- Business key: `facility_id`.

The table contains overall hospital ratings, mortality, safety, readmission, patient experience and timely/effective care measurements.

Thirteen numerical measurement columns were converted from strings into integers.

For each numerical metric, a status column was created:

- `AVAILABLE`: Valid numerical source value.
- `NOT_AVAILABLE`: Source explicitly reports that the measurement is unavailable.
- `MISSING`: Source contains a null or blank value.
- `INVALID`: Unexpected nonnumeric source value.

The original raw overall rating and its availability status were retained.

Zero was preserved as a valid numerical measurement, not treated as missing.

### C. State-level aggregate

**Table:** `dbo.gold_agg_hospital_state`

Purpose: Provide geographical analytics for business reporting.

- Records: 56.
- Grain: One row per geographical code.

Metrics include:

- Total hospitals.
- Hospitals with available ratings.
- Hospitals without available ratings.
- Average overall rating.
- Counts of ratings from one to five.
- Rating availability percentage.

The aggregation includes 50 US states, Washington, DC, and five US territories/insular areas.

The average rating excludes unavailable ratings because these are represented as NULL rather than zero.

## 4. Transformation and modelling decisions

The Gold implementation follows a dimensional modelling approach.

The hospital dimension stores descriptive attributes, while the fact table stores measurements.

The two tables connect through `facility_id`.

A LEFT JOIN was used to preserve the complete hospital population when building the geographical reporting dataset.

All three tables were written as Delta tables using controlled overwrite operations for the current development snapshot.

This is not yet an incremental production ingestion strategy. Historical snapshot handling and slowly changing dimensions remain future design considerations.

## 5. Data quality and validation evidence

### Source and key validation

| Check | Result |
|---|---:|
| Silver records | 5,435 |
| Distinct facility IDs | 5,435 |
| Missing facility IDs | 0 |
| Duplicate facility IDs | 0 |

### Overall rating validation

| Status | Records |
|---|---:|
| AVAILABLE | 3,166 |
| NOT_AVAILABLE | 2,269 |
| Total | 5,435 |

### Numerical metric validation

All 13 numerical metrics were converted and classified.

The status distributions reconciled to 5,435 records for each metric. No MISSING or INVALID groups appeared in the observed validation results.

### Fact-dimension integrity

| Check | Result |
|---|---:|
| Orphan fact records | 0 |
| Duplicate fact IDs | 0 |
| Referential integrity | PASS |

### Gold aggregation reconciliation

| Check | Expected | Actual |
|---|---:|---:|
| Total hospitals | 5,435 | 5,435 |
| Available ratings | 3,166 | 3,166 |
| Unavailable ratings | 2,269 | 2,269 |
| Rating category total | 3,166 | 3,166 |
| Geographical groups | 56 | 56 |

**Result: GOLD AGGREGATION VALIDATION PASSED**

## 6. SQL analytics verification

The persisted aggregate was successfully queried through the Microsoft Fabric Lakehouse SQL analytics endpoint.

The following query returned the ten geographical groups with the highest hospital counts:

```sql
SELECT TOP 10
    state,
    total_hospitals,
    average_hospital_rating,
    rating_availability_percentage
FROM dbo.gold_agg_hospital_state
ORDER BY total_hospitals DESC;
```

Selected results:

| Code | Hospitals | Average rating | Availability |
|---|---:|---:|---:|
| TX | 470 | 3.38 | 46.17% |
| CA | 378 | 3.10 | 73.81% |
| FL | 223 | 3.06 | 75.34% |
| IL | 193 | 3.03 | 69.95% |
| OH | 193 | 3.59 | 65.80% |

These results demonstrate that the persisted Gold aggregate supports analytical queries.

## 7. Business value

The Gold layer enables business users to:

- Compare hospital ratings across geographical areas.
- Identify geographical groups with large hospital populations.
- Understand the availability of hospital quality measurements.
- Examine the distribution of hospital ratings.
- Query consistent analytical tables without repeating the original Silver transformations.

Rating availability is reported separately to avoid misleading comparisons caused by missing measurements.

## 8. Limitations and future considerations

1. The dataset represents a CMS snapshot, not a historical time series.
2. The current fact grain is one record per hospital, not one record per hospital per reporting period.
3. Overwrite loading is suitable for this controlled development snapshot but requires redesign before recurring production ingestion.
4. Historical rating changes, incremental loading and slowly changing dimensions have not yet been implemented.
5. The 56 geographical codes should not be described as 56 states.
6. The source is US hospital reference data and should not be presented as Kenyan hospital statistics.

## 9. Day 5 completion record

| Deliverable | Status |
|---|---|
| Silver schema inspection | Complete |
| Hospital key validation | Complete |
| Gold hospital dimension | Persisted and verified |
| Gold hospital quality fact | Persisted and verified |
| Thirteen numerical metric conversions | Complete |
| Gold state aggregation | Persisted and verified |
| Fact-dimension integrity | Passed |
| Gold reconciliation | Passed |
| SQL endpoint verification | Passed |
| Technical documentation | Prepared for repository |

## 10. Engineering knowledge demonstrated

Day 5 provided practical experience with:

- Dimensional modelling.
- Fact and dimension tables.
- Grain definition.
- Business-key validation.
- PySpark transformations.
- String-to-integer conversion.
- Handling NULL, zero and unavailable measurements.
- Referential-integrity validation.
- Delta table persistence.
- LEFT JOIN operations.
- Grouped aggregations.
- Analytical SQL.
- Data reconciliation and business reporting.

**Day 5 outcome:** The MediBridge Gold analytical layer has been implemented and its principal validations have passed. The output is a persisted, queryable set of three Gold tables supported by recorded validation evidence.

**Next planned milestone:** Day 6 — Design the Gold analytical model further and establish its reporting requirements and SQL-accessible structures.