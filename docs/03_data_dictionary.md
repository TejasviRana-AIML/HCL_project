# Data Dictionary — Project 20: Hotel Booking and Cancellation Analysis

> **Note:** All datasets are **synthetic** (seed `2027`, Jan 2023 – Dec 2025), modeled on the *Hotel Booking Demand* schema.

---

## 1. Raw & Clean Reservation Columns (`data/raw/reservations_raw.csv`, `fact_reservations`)

| Column Name | Data Type | Nullable (Clean) | Description / Valid Domain |
| :--- | :--- | :---: | :--- |
| `reservation_id` | `VARCHAR(20)` | No (PK) | Unique reservation identifier (`RES-000001` .. `RES-060000`). |
| `property_id` | `INT` | No (FK) | Foreign key to `dim_property` (`1`, `2`, `3`). |
| `customer_id` | `VARCHAR(16)` | No (FK) | Foreign key to `dim_customer` (`CUST-00001` .. `CUST-35000`). |
| `room_id` | `INT` | No (FK) | Foreign key to `dim_room` (`1` .. `5`). |
| `source_id` | `INT` | No (FK) | Foreign key to `dim_source` (`1` .. `5`). |
| `booking_date` | `DATE` | No (FK) | Date reservation was created (`YYYY-MM-DD`, links to `dim_calendar.date_key`). |
| `arrival_date` | `DATE` | No (FK) | Scheduled check-in date (`2023-01-01` to `2025-12-31`, links to `dim_calendar.date_key`). |
| `lead_time_days` | `INT` | No | Derived: `(arrival_date - booking_date)` in days (`>= 0` in clean data). |
| `nights` | `INT` | No | Length of stay in nights (`>= 1` in clean data; `0` quarantined). |
| `adults` | `INT` | No | Number of adult guests (`1` to `4`). |
| `children` | `INT` | No | Number of child guests (`0` to `3`). |
| `country` | `VARCHAR(50)` | No | Guest country of origin (`'Unknown'` imputed when missing in raw). |
| `customer_type` | `VARCHAR(30)` | No | Segment: `Transient`, `Transient-Party`, `Contract`, `Group`. |
| `meal_plan` | `VARCHAR(10)` | No | Meal package: `BB` (Bed & Breakfast), `HB` (Half Board), `FB` (Full Board), `SC` (Self Catering). |
| `deposit_type` | `VARCHAR(20)` | No | Deposit policy: `No Deposit`, `Non Refund`, `Refundable`. |
| `previous_cancellations` | `INT` | No | Count of prior cancelled bookings by the guest (`0` to `5`). |
| `special_requests` | `INT` | No | Number of special requests submitted (`0` to `4`). |
| `daily_rate` | `DECIMAL(10,2)` | No | Agreed nightly room rate in USD (`> 0` in clean data). |
| `reservation_status` | `VARCHAR(20)` | No | Final booking outcome: `Checked-Out`, `Cancelled`, or `No-Show`. |
| `cancellation_date` | `DATE` | Yes | Date cancelled (`YYYY-MM-DD`) when `reservation_status = 'Cancelled'`; `NULL` for `Checked-Out` and `No-Show`. |

---

## 2. Engineered Python Features (Added During Cleaning)

| Column Name | Data Type | Formula / Rule |
| :--- | :--- | :--- |
| `lead_time_band` | `VARCHAR(20)` | Bins on `lead_time_days`: `0-3 days`, `4-14 days`, `15-45 days`, `46-120 days`, `121+ days`. |
| `booking_month` | `VARCHAR(7)` | `YYYY-MM` formatted month of `booking_date`. |
| `arrival_month` | `VARCHAR(7)` | `YYYY-MM` formatted month of `arrival_date`. |
| `is_weekend_arrival` | `INT` (`0`/`1`) | `1` if `arrival_date` falls on Saturday or Sunday (`dayofweek >= 5`), else `0`. |
| `stay_length_band` | `VARCHAR(20)` | Bins on `nights`: `1-2 nights`, `3-5 nights`, `6-10 nights`, `11+ nights`. |
| `gross_revenue` | `DECIMAL(12,2)` | `daily_rate * nights` (realised only when `reservation_status = 'Checked-Out'`). |

---

## 3. Dimension Tables

### `dim_property`
- `property_id` (PK, `INT`): `1`, `2`, `3`
- `property_name` (`VARCHAR(50)`): `City Hotel`, `Resort Hotel`, `Airport Hotel`
- `city` (`VARCHAR(50)`): `Metro Center`, `Coastal Bay`, `Aero District`
- `star_rating` (`INT`): `4` or `5`
- `total_rooms` (`INT`): Total physical room inventory

### `dim_customer`
- `customer_id` (PK, `VARCHAR(16)`): Unique guest ID
- `country` (`VARCHAR(50)`): Guest country (`'Unknown'` if missing)
- `customer_type` (`VARCHAR(30)`): Primary segment
- `is_repeat_guest` (`INT`): `1` if guest has `> 1` clean reservation or repeat flag, else `0`

### `dim_room`
- `room_id` (PK, `INT`): `1` to `5`
- `room_code` (`VARCHAR(10)`): `STD`, `DLX`, `EXE`, `FAM`, `SUI`
- `room_type` (`VARCHAR(30)`): `Standard`, `Deluxe`, `Executive`, `Family`, `Suite`
- `max_occupancy` (`INT`): `2` to `5`
- `base_rate` (`DECIMAL(10,2)`): Reference nightly rate (USD)

### `dim_source` (Booking Channel)
- `source_id` (PK, `INT`): `1` to `5`
- `source_name` (`VARCHAR(40)`): `Direct Website`, `Online Travel Agent`, `Corporate`, `Travel Agent`, `Walk-In / Phone`
- `channel_group` (`VARCHAR(20)`): `Direct`, `OTA`, `B2B`, `Offline`
- `commission_pct` (`DECIMAL(5,2)`): Channel commission rate (`0.00` to `18.00`)

### `dim_calendar`
- `date_key` (PK, `DATE`): Calendar date (`2022-01-01` to `2026-03-31`)
- `year` (`INT`): Calendar year
- `quarter` (`INT`): `1` to `4`
- `quarter_label` (`VARCHAR(4)`): `Q1` to `Q4`
- `month_num` (`INT`): `1` to `12`
- `month_name` (`VARCHAR(15)`): `January` .. `December`
- `year_month` (`VARCHAR(7)`): `YYYY-MM`
- `day_of_week` (`VARCHAR(15)`): `Monday` .. `Sunday`
- `is_weekend` (`INT`): `1` for Saturday/Sunday, else `0`
