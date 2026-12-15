# Software Requirements Specification (SRS) — Project 20

**Project Title:** Hotel Booking and Cancellation Analysis  
**Version:** 1.0  
**Data Policy:** Synthetic dataset (seed `2027`, 36 months Jan 2023 – Dec 2025)

---

## 1. Functional Requirements (FR)

| ID | Requirement Title | Description | Acceptance Criterion |
| :--- | :--- | :--- | :--- |
| **FR-01** | Synthetic Data Generation | Generate 60,000 base reservations across 3 properties (`City Hotel`, `Resort Hotel`, `Airport Hotel`) using fixed seed `2027` and inject ~2.5% duplicates, ~4% missing country, ~1.2% zero-night stays, negative lead times, invalid rates, invalid cancellation dates, and inconsistent text. | Re-running `src/generate_data.py` produces the exact same CSV output and row counts. |
| **FR-02** | Deduplication & Logging | Detect duplicate `reservation_id` records, retain the first valid record, export removed duplicates to `data/clean/duplicates_removed.csv`, and record exact `rows_affected` in `reports/data_quality_log.csv`. | Zero duplicate `reservation_id` values exist in clean output. |
| **FR-03** | Zero Silent Drops & Quarantine | Quarantine invalid rows (`nights <= 0`, `lead_time_days < 0`, `daily_rate <= 0`, invalid `cancellation_date`) into `data/clean/quarantined_reservations.csv` with a `quarantine_reason` column. | `raw_rows == clean_rows + duplicate_rows + quarantined_rows` holds exactly. |
| **FR-04** | Missing Value & Text Standardization | Impute missing `country` values to `'Unknown'` without dropping rows; trim whitespace and normalize casing across categorical columns; log every rule in `reports/data_quality_log.csv`. | Zero null `country` values remain in clean data. |
| **FR-05** | Feature Engineering | Compute `lead_time_days = arrival_date - booking_date`, `lead_time_band` (`0-3`, `4-14`, `15-45`, `46-120`, `121+ days`), `booking_month`, `arrival_month`, `is_weekend_arrival`, and `stay_length_band`. | All 6 derived columns exist and match date arithmetic. |
| **FR-06** | Star-Schema Persistence | Export normalized star-schema CSVs (`fact_reservations`, `dim_property`, `dim_customer`, `dim_room`, `dim_source`, `dim_calendar`) and verify zero orphan foreign keys. | 100% referential integrity between `fact_reservations` and all 5 dimension tables. |
| **FR-07** | SQLite & Oracle SQL Analytics | Provide `sql/schema.sql` (SQLite) and Oracle SQL scripts (`ddl`, `load`, `views`, 7 business queries using `JOIN`, `GROUP BY`, `CASE`, `LAG`) plus a Python runner that builds SQLite and exports CSV results. | All 7 queries execute cleanly in SQLite and export CSVs to `reports/`. |
| **FR-08** | Cross-Engine Reconciliation | Compare cancellation rate by `arrival_month`, `source_name`, and `lead_time_band` between Python and SQLite SQL, saving `reports/reconciliation.csv` (`slice`, `python`, `sql`, `difference`). | Maximum absolute difference `<= 0.0001` across every slice. |
| **FR-09** | Automated Testing | Provide `tests/test_pipeline.py` covering zero-night stays, missing country, duplicate bookings, KPI rules (ADR Checked-Out only), and reconciliation, writing `reports/test_results.csv`. | All pytest cases pass (`PASS`) with zero failures. |
| **FR-10** | Interactive Visualization & BI | Provide 5 matplotlib charts (`src/analyze_bookings.py`), an executable Jupyter notebook, a Streamlit app (`app/streamlit_app.py`), and Power BI DAX + 3-page build guide. | Charts, notebook, and Streamlit render cleanly using real clean data. |

---

## 2. Non-Functional Requirements (NFR)

| ID | Category | Description | Target / Constraint |
| :--- | :--- | :--- | :--- |
| **NFR-01** | Reproducibility | All random sampling and shuffling use fixed seed `2027`. | Bit-for-bit identical clean datasets on repeated runs. |
| **NFR-02** | Performance | Data generation, cleaning, and SQLite query execution complete quickly on a student laptop. | Full pipeline runs in `< 30 seconds` on standard hardware. |
| **NFR-03** | Auditability | Every data transformation and row removal is explicitly logged with reason codes. | `reports/data_quality_log.csv` + quarantine CSVs cover 100% of affected rows. |
| **NFR-04** | Portability | SQLite scripts run with Python's standard `sqlite3` library; Oracle scripts document Oracle-specific syntax differences (`NUMBER`, `VARCHAR2`, `DATE`, `TRUNC`, `FETCH FIRST`). | Zero external DB server required for local verification. |
| **NFR-05** | Clarity & Transparency | All documentation, notebooks, and UI clearly disclose that data is synthetic, and code includes concise comments for B.Tech viva defense. | Synthetic-data disclaimer visible in README, docs, notebook, and Streamlit footer/caption. |
| **NFR-06** | Repository Hygiene | Raw/clean data artifacts stay under GitHub's 50 MB limit (or are ignored with regeneration steps), and commits remain modular by task. | Clean Git history with logical per-task commits. |
