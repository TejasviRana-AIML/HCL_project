# Data-Quality Audit Report — Project 20

> **Dataset Notice:** All metrics below come from running [`src/clean_data.py`](../src/clean_data.py) on the **synthetic** raw dataset (`data/raw/reservations_raw.csv`, seed `2027`).

---

## 1. Row-Level Reconciliation (Zero Silent Drops)

| Bucket | Row Count | Share of Raw | Output Artifact |
| :--- | ---: | ---: | :--- |
| **Raw Input Rows** | **61,500** | 100.00% | `data/raw/reservations_raw.csv` |
| Clean Star-Schema Fact Rows | 58,440 | 95.02% | `data/clean/fact_reservations.csv` |
| Duplicates Removed (`reservation_id`) | 1,500 | 2.44% | `data/clean/duplicates_removed.csv` |
| Quarantined Invalid Rows | 1,560 | 2.54% | `data/clean/quarantined_reservations.csv` |
| **Accounting Check (`Clean + Duplicates + Quarantined`)** | **61,500** | **100.00%** | Exact match (`0` silent drops) |

---

## 2. Rules Applied (`reports/data_quality_log.csv`)

| Issue | Rule Applied | Rows Affected | Action Type |
| :--- | :--- | ---: | :--- |
| `duplicate_reservation_id` | Keep first `reservation_id`; move duplicates to `duplicates_removed.csv` | 1,500 | Deduplication |
| `inconsistent_text` | Trim extra spaces and normalize canonical casing across text fields | 3,600 | Standardized in place |
| `missing_country` | Impute missing or blank `country` as `'Unknown'` (`0` rows dropped) | 2,400 | Imputed in place |
| `zero_night_stay` | Quarantine rows with `nights <= 0` or null | 720 | Quarantined |
| `negative_lead_time` | Quarantine rows where `arrival_date < booking_date` | 300 | Quarantined |
| `invalid_daily_rate` | Quarantine rows with `daily_rate <= 0`, null, or `> 2000` | 300 | Quarantined |
| `invalid_cancellation_date` | Quarantine inconsistent `cancellation_date` vs status/arrival | 240 | Quarantined |

---

## 3. Integrity Verification Post-Cleaning
- **Unique Primary Key:** `fact_reservations.reservation_id` has `58,440` unique values (`0` duplicates).
- **Zero Orphan Keys:** Every `property_id`, `customer_id`, `room_id`, `source_id`, `booking_date`, and `arrival_date` in `fact_reservations` matches a valid primary key in `dim_property`, `dim_customer`, `dim_room`, `dim_source`, and `dim_calendar`.
- **Engineered Features Verified:** `lead_time_days`, `lead_time_band`, `booking_month`, `arrival_month`, `is_weekend_arrival`, and `stay_length_band` are populated for all `58,440` clean rows.
