# Project 20: Hotel Booking and Cancellation Analysis — Overview, KPIs & Assumptions

> **Important Data Note:** All reservation records used in this project are **100% synthetic** (generated programmatically in Python with fixed seed `2027` over 36 months from January 2023 to December 2025). The schema, column names, and booking patterns are modeled after the public *Hotel Booking Demand* dataset for educational verification, so analytical insights represent simulated behavior rather than real-world hotel performance.

---

## 1. Project Synopsis

Hotel cancellations create major revenue uncertainty, wasted room inventory, and staffing mismatches across City, Resort, and Airport properties. This project builds an end-to-end analytics pipeline using **Python**, **SQL (SQLite for local verification + Oracle SQL scripts for production)**, **Power BI**, and a **Streamlit** interactive demo app.

Starting from raw booking logs containing realistic data-quality flaws (duplicate bookings, missing countries, zero-night stays, negative lead times, invalid rates, invalid cancellation dates, and messy text), the pipeline cleans and quarantines bad records without silent drops, models the clean data in a **6-table Star Schema**, reconciles cancellation KPIs across Python and SQL (`reports/reconciliation.csv`), identifies high-risk cancellation segments, and delivers executive dashboards and actionable recommendations.

---

## 2. Problem Statement

Hotel revenue managers lose substantial forecasted room revenue when guests cancel late or fail to arrive (`No-Show`), while raw reservation exports often contain duplicate entries, zero-night glitches, and missing guest metadata that distort KPIs. Without a unified, validated pipeline linking booking channels, lead-time buckets, deposit policies, and guest history to cancellation risk, properties cannot accurately forecast occupancy, price rooms dynamically, or tighten cancellation rules for high-risk segments.

---

## 3. Four Measurable Objectives

1. **Data Quality & Zero Silent Drops (100% Accounting):** Build a reproducible Python cleaning pipeline that detects, logs (`reports/data_quality_log.csv`), and separates duplicates and invalid rows into quarantine files such that `raw_rows = clean_rows + duplicate_rows + quarantined_rows` holds with `0` duplicate `reservation_id`s and `0` orphan foreign keys.
2. **Cross-Platform KPI Reconciliation (0.00% Discrepancy):** Compute cancellation rate by arrival month, booking channel (`dim_source`), and lead-time band identically in Python and SQL (`reports/reconciliation.csv`), achieving an absolute difference `<= 0.0001` (0.01 percentage points) across all slices.
3. **High-Risk Booking Profile Quantification:** Identify and quantify the highest-risk booking profile across lead-time band, booking channel, deposit type, customer type, and previous cancellations, demonstrating a cancellation rate significantly above the overall baseline rate.
4. **Decision-Ready BI & Interactive Delivery:** Deliver an Oracle-ready Star Schema (`fact_reservations` + 5 dimensions), 7 analytical SQL queries, 5 publication-ready charts, a 3-page Power BI build guide with DAX measures and drill-down/drill-through, and a working Streamlit dashboard.

---

## 4. Five Business Questions

1. **Seasonality & Volume:** How do monthly booking volumes, cancellation rates, and realised revenue vary across the 36 months (Jan 2023 – Dec 2025) and between City Hotel, Resort Hotel, and Airport Hotel?
2. **Lead-Time Impact:** How strongly does booking lead time (`0-3`, `4-14`, `15-45`, `46-120`, `121+ days`) drive cancellation probability, and which lead-time band accounts for the largest share of lost revenue?
3. **Channel Performance:** Which booking channels (`Direct Website`, `Online Travel Agent`, `Corporate`, `Travel Agent`, `Walk-In / Phone`) deliver the highest net realised revenue versus the highest cancellation rate?
4. **Deposit & Guest Loyalty Effect:** How effectively do `Non-Refund` deposits and repeat-guest history reduce cancellations compared with `No Deposit` transient bookings?
5. **High-Risk Profile:** What combination of lead-time band, channel, deposit type, customer type, and prior cancellation history forms the single highest-risk booking profile, and what policy changes would recover the most revenue?

---

## 5. KPI Definitions and Exact Formulas

| KPI Name | Exact Formula | Scope / Rule |
| :--- | :--- | :--- |
| **Cancellation Rate** | `COUNT(reservation_status = 'Cancelled') / COUNT(*)` | Computed on **clean reservations** (`Checked-Out`, `Cancelled`, `No-Show`). Expressed as a ratio (`0.0000`) or percentage (`%`). |
| **Average Lead Time (Days)** | `SUM(lead_time_days) / COUNT(*)` where `lead_time_days = arrival_date - booking_date` | Computed on **clean reservations** (`lead_time_days >= 0`). |
| **Average Length of Stay (ALOS)** | `SUM(nights) / COUNT(*)` | Computed on **clean reservations** (`nights >= 1`, since zero-night stays are quarantined). |
| **Average Daily Rate (ADR)** | `SUM(daily_rate * nights) / SUM(nights)` | **Checked-Out reservations ONLY.** Never include `Cancelled` or `No-Show` rows. |
| **Realised Revenue** | `SUM(daily_rate * nights)` | **Checked-Out reservations ONLY.** Actual earned room revenue. |
| **Revenue Lost to Cancellations** | `SUM(daily_rate * nights)` | **Cancelled reservations ONLY.** Estimated gross room revenue lost due to cancellations. |
| **No-Show Rate** *(supporting)* | `COUNT(reservation_status = 'No-Show') / COUNT(*)` | Computed on **clean reservations** to separate no-shows from explicit cancellations. |

---

## 6. Synthetic Data Assumptions & Injected Flaws

### 6.1 Generation Parameters
- **Fixed Random Seed:** `2027` (ensures identical regeneration on any machine).
- **Time Horizon:** 36 arrival months from `2023-01-01` to `2025-12-31` (booking dates extend back into `2022` for long lead times).
- **Volume:** `60,000` base reservations plus `~2.5%` (`1,500`) injected duplicate rows = `61,500` total raw rows.
- **Properties (3):**
  1. `City Hotel` (`property_id = 1`, highest volume ~48%, business + leisure mix)
  2. `Resort Hotel` (`property_id = 2`, ~32%, strong summer/holiday peaks, longer stays, higher ADR)
  3. `Airport Hotel` (`property_id = 3`, ~20%, short 1–2 night stays, short lead times)

### 6.2 Realistic Behavioral Assumptions
1. **Summer & Holiday Seasonality:** Arrival demand peaks in June–August (summer) and December (year-end holidays), with slight rate uplifts during peak months.
2. **Lead-Time Effect:** Longer lead times (`46-120` and `121+ days`) have substantially higher cancellation probabilities because guest plans change over long horizons, whereas `0-3 days` last-minute bookings rarely cancel.
3. **Channel Behavior:** `Online Travel Agent` (OTA) bookings carry higher cancellation rates due to free-cancellation comparison shopping, while `Direct Website`, `Corporate`, and `Walk-In / Phone` show lower cancellation rates.
4. **Deposit Policy:** `Non-Refund` deposits cancel far less often than `No Deposit` bookings, because guests face financial forfeiture.
5. **Guest Loyalty & Prior Cancellations:** Repeat guests (`is_repeat_guest = 1`) cancel less frequently, whereas guests with `previous_cancellations > 0` cancel significantly more often.
6. **Stay Length & Rate Bounds:** Valid stays span `1` to `21` nights; valid daily rates span `$45` to `$650` depending on property, room type, meal plan, and season.

### 6.3 Deliberately Injected Data-Quality Issues (For Pipeline Testing)
| Issue | Approx. Injected Rate | How Cleaning Handles It |
| :--- | :---: | :--- |
| **Duplicate reservations** | ~2.5% (`~1,500` rows) | Deduplicate on `reservation_id` (keep first); move duplicates to `data/clean/duplicates_removed.csv` and log count. |
| **Missing country** | ~4.0% (`~2,400` rows) | Impute `country = 'Unknown'` (do **not** drop rows); log count. |
| **Zero-night stays (`nights = 0`)** | ~1.2% (`~720` rows) | Quarantine to `data/clean/quarantined_reservations.csv` with reason `zero_night_stay`; log count. |
| **Negative lead times (`arrival_date < booking_date`)** | ~0.5% (`~300` rows) | Quarantine with reason `negative_lead_time`; log count. |
| **Invalid daily rates (`daily_rate <= 0` or extreme/null)** | ~0.5% (`~300` rows) | Quarantine with reason `invalid_daily_rate`; log count. |
| **Invalid cancellation dates** | ~0.4% (`~240` rows) | Quarantine if `Cancelled` has null `cancellation_date` or `cancellation_date > arrival_date`, or `Checked-Out` has non-null `cancellation_date`; log count. |
| **Inconsistent text (mixed case, extra spaces)** | ~6.0% (`~3,600` rows) | Trim whitespace and normalize canonical casing (`customer_type`, `meal_plan`, `deposit_type`, `reservation_status`, `country`); log count. |
