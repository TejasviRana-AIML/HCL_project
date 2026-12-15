# Project 20: Hotel Booking and Cancellation Analysis

> **Synthetic Data Notice:** All reservation records in this repository are **100% synthetic** (generated with fixed seed `2027` over 36 months from January 2023 to December 2025 across City Hotel, Resort Hotel, and Airport Hotel). The structure and column names follow the public *Hotel Booking Demand* dataset for educational verification; insights reflect simulated behavior rather than real-world hotel operations.

---

## Project Card
- **Project No.:** 20
- **Title:** Hotel Booking and Cancellation Analysis
- **Domain:** Travel, transport and food
- **Core Focus:** Python lead-time features; SQL cancellation-rate queries; Power BI booking dashboard (+ Streamlit quick demo)
- **Tools:** Python 3.12 (`pandas`, `numpy`, `matplotlib`, `pytest`, `streamlit`), SQLite (local verification), Oracle SQL (final scripts), Power BI Desktop, Git

---

## Phase Progress
- [x] **Phase 0 — Repo Setup:** Folder structure and `.gitignore` created.
- [x] **Phase 1 — Documents:** Problem statement, 4 measurable objectives, 5 business questions, KPI definitions, synopsis, SRS (`FR`/`NFR`), data dictionary, star-schema diagram, assumptions, and demo video script.
- [x] **Phase 2 — Synthetic Data Generation:** `src/generate_data.py` executed (seed `2027`, `61,500` raw rows = `60,000` base + `1,500` duplicates, `7.42 MB`).
- [x] **Phase 3 — Cleaning, Quarantine & Star-Schema Export:** `src/clean_data.py` validated (`61,500` raw = `58,440` clean + `1,500` duplicates + `1,560` quarantined; zero orphan keys; `reports/data_quality_log.csv` & `reports/data_quality_report.md`).
- [x] **Phase 4 — SQL (SQLite Verification + Oracle SQL Scripts & Reconciliation):** Checked on SQLite (`sql/run_sqlite_pipeline.py`, `46` slices reconciled with `0.00000000` max diff in `reports/reconciliation.csv`); Oracle scripts prepared in `sql/oracle/` (not yet executed on an Oracle instance).
- [x] **Phase 5 — Analysis Charts, Notebook & Insights:** `src/analyze_bookings.py` (`5` charts in `reports/`), executed `notebooks/hotel_booking_analysis.ipynb`, and `reports/insights_summary.md` (`27.24%` cancel rate, `$191.92` Checked-Out ADR, `$26.08M` realised revenue).
- [x] **Phase 6 — Automated Tests (`pytest`):** `tests/test_pipeline.py` (`8/8` cases `PASS`, saved `reports/test_results.csv`).
- [x] **Phase 7 — Streamlit Interactive App:** `app/streamlit_app.py` verified via `AppTest` (`3` sidebar filters, `4` KPI tiles, `3` charts, synthetic-data caption).
- [x] **Phase 8 — Power BI Files:** DAX measures (`powerbi/dax_measures.md`) and 3-page build guide with drill-down & drill-through (`powerbi/powerbi_build_guide.md`). Binary `.pbix` build is pending manual Power BI Desktop step.

---

## How to Run the Pipeline Locally

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Run Data Generation, Cleaning & Star-Schema Export
```powershell
python src/generate_data.py
python src/clean_data.py
```
- Outputs raw dataset to `data/raw/reservations_raw.csv` (`7.42 MB`, well under GitHub's 50 MB limit).
- Outputs clean Star-Schema tables (`fact_reservations.csv`, `dim_property.csv`, `dim_customer.csv`, `dim_room.csv`, `dim_source.csv`, `dim_calendar.csv`), `duplicates_removed.csv`, `quarantined_reservations.csv`, and `reports/data_quality_log.csv`.

### 3. Build SQLite Database, Run 7 SQL Queries & Reconcile Python vs. SQL
```powershell
python sql/run_sqlite_pipeline.py
```
- Rebuilds `data/hotel_bookings.db` (ignored by `.gitignore`), runs `sql/queries_sqlite.sql`, exports `reports/sql_q1_*.csv` .. `reports/sql_q7_*.csv`, and verifies `reports/reconciliation.csv` (`0.00000000` max diff).
- **Important:** SQL execution was verified on **SQLite**, not on a live Oracle database. Run `sql/oracle/01_oracle_ddl.sql` .. `04_oracle_queries.sql` manually in Oracle SQL Developer / SQL*Plus.

### 4. Generate Charts & Run Automated Tests
```powershell
python src/analyze_bookings.py
python -m pytest -v
```
- Saves 5 PNG charts in `reports/` and `reports/test_results.csv` (`8/8` passing).

### 5. Launch the Streamlit Demo App
```powershell
streamlit run app/streamlit_app.py
```

---

## Verification & Pending Manual Steps
- **SQL Verification:** Checked and reconciled on **SQLite** (`46` slices: 36 months + 5 channels + 5 lead-time bands). Oracle SQL scripts (`sql/oracle/`) are ready for manual execution.
- **Excel Pivot Check:** Not completed automatically—a Python script does not count as an Excel check. Excel verification is complete only after building an Excel PivotTable directly from `data/clean/fact_reservations.csv` yourself.
- **Power BI `.pbix` & Demo Video:** Follow `powerbi/powerbi_build_guide.md` in Power BI Desktop to save `powerbi/hotel_bookings_dashboard.pbix`, and record the walkthrough using `docs/05_demo_video_script.md`.

---

## Key Deliverables Index
- **Docs:** [`docs/01_project_overview_and_kpis.md`](docs/01_project_overview_and_kpis.md), [`docs/02_srs.md`](docs/02_srs.md), [`docs/03_data_dictionary.md`](docs/03_data_dictionary.md), [`docs/04_star_schema.md`](docs/04_star_schema.md), [`docs/05_demo_video_script.md`](docs/05_demo_video_script.md)
- **Source Code:** [`src/generate_data.py`](src/generate_data.py), [`src/clean_data.py`](src/clean_data.py), [`src/analyze_bookings.py`](src/analyze_bookings.py)
- **Notebook:** [`notebooks/hotel_booking_analysis.ipynb`](notebooks/hotel_booking_analysis.ipynb)
- **SQL:** [`sql/schema.sql`](sql/schema.sql), [`sql/queries_sqlite.sql`](sql/queries_sqlite.sql), [`sql/run_sqlite_pipeline.py`](sql/run_sqlite_pipeline.py), [`sql/oracle/`](sql/oracle/)
- **Reports:** [`reports/data_quality_log.csv`](reports/data_quality_log.csv), [`reports/data_quality_report.md`](reports/data_quality_report.md), [`reports/reconciliation.csv`](reports/reconciliation.csv), [`reports/insights_summary.md`](reports/insights_summary.md), [`reports/test_results.csv`](reports/test_results.csv)
- **Power BI & App:** [`powerbi/dax_measures.md`](powerbi/dax_measures.md), [`powerbi/powerbi_build_guide.md`](powerbi/powerbi_build_guide.md), [`app/streamlit_app.py`](app/streamlit_app.py)
- **Tests:** [`tests/test_pipeline.py`](tests/test_pipeline.py)
