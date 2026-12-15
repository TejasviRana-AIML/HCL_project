# Demo Video Script — Project 20: Hotel Booking and Cancellation Analysis

**Target Length:** 4 to 5 minutes  
**Audience:** Faculty evaluator / Data Analytics mentor  
**Goal:** Walk through the problem, synthetic dataset, cleaning & quarantine audit, SQL/Python reconciliation, high-risk booking profile, Power BI design, and live Streamlit demo.

---

## Scene 1: Introduction & Problem Statement (0:00 – 0:45)
- **On Screen:** Project `README.md` and `docs/01_project_overview_and_kpis.md`.
- **Narration:**
  > "Hello, I am presenting Project 20: **Hotel Booking and Cancellation Analysis** in the Travel, Transport, and Food domain. Hotel revenue teams face heavy losses from cancellations and no-shows, while messy booking logs make forecasting unreliable. All data in this project is **100% synthetic**—generated with fixed seed `2027` over 36 months from January 2023 to December 2025 across three properties: City Hotel, Resort Hotel, and Airport Hotel—modeled after the public Hotel Booking Demand schema."

---

## Scene 2: Data Quality & Python Cleaning Pipeline (0:45 – 1:45)
- **On Screen:** Terminal running `src/generate_data.py` and `src/clean_data.py`, then opening `reports/data_quality_log.csv`.
- **Narration:**
  > "First, our generator injects realistic patterns—summer/holiday seasonality, higher cancellations on long lead times, and lower cancellations on Non-Refund deposits—along with deliberate flaws: ~2.5% duplicate bookings, ~4% missing countries, ~1.2% zero-night stays, negative lead times, invalid daily rates, invalid cancellation dates, and inconsistent text casing.
  > When `clean_data.py` runs, **no row is dropped silently**. Duplicates go to `duplicates_removed.csv`, invalid rows go to `quarantined_reservations.csv` with exact reason codes, missing countries are imputed as `'Unknown'`, and text is standardized. As logged in `data_quality_log.csv`, `raw_rows` equals `clean_rows + duplicates + quarantined` to the exact row."

---

## Scene 3: Star Schema, SQLite Verification & Reconciliation (1:45 – 2:45)
- **On Screen:** `docs/04_star_schema.md`, `sql/run_sqlite_pipeline.py`, and `reports/reconciliation.csv`.
- **Narration:**
  > "Clean data is exported into a 6-table Star Schema: `fact_reservations` plus `dim_property`, `dim_customer`, `dim_room`, `dim_source`, and `dim_calendar`, with zero orphan keys.
  > We verify all 7 business queries in SQLite (`JOIN`, `GROUP BY`, `CASE`, and `LAG`) and provide matching Oracle SQL DDL, load, view, and query scripts. Importantly, `reports/reconciliation.csv` compares cancellation rates by month, channel, and lead-time band between Python and SQL—confirming a 0.0000 difference across every slice, and verifying that ADR only includes `Checked-Out` reservations."

---

## Scene 4: Insights, High-Risk Profile & Tests (2:45 – 3:35)
- **On Screen:** `pytest` output / `reports/test_results.csv`, plus charts in `reports/` (`01_monthly_cancellation_trend.png` .. `05_high_risk_segments.png`).
- **Narration:**
  > "Our automated `pytest` suite verifies zero-night stays, missing country handling, duplicate removal, ADR scope, and Python-SQL reconciliation—all passing. From the analysis charts, we see cancellation risk rises sharply with lead time (`121+ days`), peaks on `No Deposit` OTA bookings by `Transient` guests with prior cancellations, and drops significantly for `Non-Refund` deposits and repeat guests."

---

## Scene 5: Power BI Design & Live Streamlit Demo (3:35 – 4:45)
- **On Screen:** `powerbi/dax_measures.md` and live `streamlit run app/streamlit_app.py` in browser (toggling month, channel, and lead-time band filters).
- **Narration:**
  > "For BI delivery, `powerbi/` contains all DAX measures and a 3-page build guide—Overview, Source & Lead Time, and High-Risk Bookings—with `Year > Quarter > Month` drill-down and a reservation drill-through page. Finally, our Streamlit app lets stakeholders filter interactively by month, channel, and lead-time band, displaying the 4 core KPI tiles and 3 interactive charts with a clear synthetic-data caption. Thank you!"
