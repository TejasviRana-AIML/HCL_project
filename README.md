# Project 20: Hotel Booking and Cancellation Analysis

> **Synthetic Data Notice:** All data in this repository is **100% synthetic** (generated with fixed seed `2027` for Jan 2023 – Dec 2025 across City Hotel, Resort Hotel, and Airport Hotel). It follows the schema and patterns of the public *Hotel Booking Demand* dataset for educational verification, so insights reflect simulated patterns rather than real-world hotel operations.

## Project Card
- **Project No.:** 20
- **Domain:** Travel, Transport and Food
- **Core Focus:** Python lead-time features; SQL cancellation-rate queries; Power BI booking dashboard (+ Streamlit quick demo)
- **Tools:** Python 3.12 (`pandas`, `numpy`, `matplotlib`, `pytest`, `streamlit`), SQLite (local verification), Oracle SQL (final scripts), Power BI Desktop, Git

## Phase Progress
- [x] **Phase 0 — Repo Setup:** Folder structure and `.gitignore` created.
- [x] **Phase 1 — Documents:** Problem statement, 4 measurable objectives, 5 business questions, KPI definitions, synopsis, SRS (`FR`/`NFR`), data dictionary, star-schema diagram, assumptions, and demo video script.
- [x] **Phase 2 — Synthetic Data Generation:** `src/generate_data.py` created and executed (seed `2027`, `61,500` raw rows = `60,000` base + `1,500` duplicates, `7.42 MB`).
- [x] **Phase 3 — Cleaning, Quarantine & Star-Schema Export:** `src/clean_data.py` validated (`61,500` raw = `58,440` clean + `1,500` duplicates + `1,560` quarantined; zero orphan keys; `reports/data_quality_log.csv` & `reports/data_quality_report.md`).
- [x] **Phase 4 — SQL (SQLite Verification + Oracle SQL Scripts & Reconciliation):** Checked on SQLite (`sql/run_sqlite_pipeline.py`, `46` slices reconciled with `0.000000` max diff in `reports/reconciliation.csv`); Oracle scripts prepared in `sql/oracle/` (not yet executed on an Oracle instance).
- [x] **Phase 5 — Analysis Charts, Notebook & Insights:** `src/analyze_bookings.py` (`5` charts in `reports/`), executed `notebooks/hotel_booking_analysis.ipynb`, and `reports/insights_summary.md` (`27.24%` cancel rate, `$191.92` Checked-Out ADR, `$26.08M` realised revenue).
- [x] **Phase 6 — Automated Tests (`pytest`):** `tests/test_pipeline.py` (`8/8` cases `PASS`, covering zero-night stays, missing country, duplicates, Checked-Out ADR, and reconciliation; saved `reports/test_results.csv`).
- [x] **Phase 7 — Streamlit Interactive App:** `app/streamlit_app.py` verified via `AppTest` (`3` sidebar filters, `4` KPI tiles, `3` charts, synthetic-data caption).
- [ ] **Phase 8 — Power BI DAX & Build Guide**

## Documentation Index
- [Overview, Business Questions, KPIs & Assumptions](docs/01_project_overview_and_kpis.md)
- [Software Requirements Specification (SRS)](docs/02_srs.md)
- [Data Dictionary](docs/03_data_dictionary.md)
- [Star-Schema Architecture](docs/04_star_schema.md)
- [Demo Video Script](docs/05_demo_video_script.md)
