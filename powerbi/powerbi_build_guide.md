# Power BI Build Guide — Project 20: Hotel Booking and Cancellation Dashboard

Follow this step-by-step guide in **Power BI Desktop** to build `powerbi/hotel_bookings_dashboard.pbix` and verify it against `reports/reconciliation.csv`.

> **Synthetic Data Note:** Include a visible footer/subtitle on Page 1 stating that all figures come from **100% synthetic data** (`seed = 2027`, Jan 2023 – Dec 2025).

---

## Step 1: Load Clean Star-Schema Tables
1. Open **Power BI Desktop** -> **Get Data** -> **Text/CSV**.
2. Load all 6 files from `data/clean/`:
   - `fact_reservations.csv`
   - `dim_property.csv`
   - `dim_customer.csv`
   - `dim_room.csv`
   - `dim_source.csv`
   - `dim_calendar.csv`
3. In **Power Query Editor**, verify types:
   - Dates (`booking_date`, `arrival_date`, `cancellation_date`, `date_key`) -> `Date`
   - `daily_rate`, `commission_pct`, `base_rate` -> `Decimal Number`
   - `nights`, `lead_time_days`, IDs -> `Whole Number` (except `reservation_id`, `customer_id` as `Text`).
4. Click **Close & Apply**.

---

## Step 2: Configure Star-Schema Relationships & Calendar Hierarchy
In **Model View**:
1. Connect `dim_property[property_id]` (1) -> `fact_reservations[property_id]` (*)
2. Connect `dim_customer[customer_id]` (1) -> `fact_reservations[customer_id]` (*)
3. Connect `dim_room[room_id]` (1) -> `fact_reservations[room_id]` (*)
4. Connect `dim_source[source_id]` (1) -> `fact_reservations[source_id]` (*)
5. Connect `dim_calendar[date_key]` (1) -> `fact_reservations[arrival_date]` (*) — **Active**
6. Connect `dim_calendar[date_key]` (1) -> `fact_reservations[booking_date]` (*) — **Inactive** (role-playing date)
7. Mark `dim_calendar` as **Date Table** (`date_key`).
8. Create a **Date Hierarchy** named `Arrival Calendar`:
   - Level 1: `dim_calendar[year]`
   - Level 2: `dim_calendar[quarter_label]`
   - Level 3: `dim_calendar[year_month]`
   *(Enables **Year > Quarter > Month** drill-down on time-series charts.)*
9. Add a sort column on `fact_reservations[lead_time_band]` (or a helper sort index `0-3 days`=1 .. `121+ days`=5) so lead-time bands sort chronologically instead of alphabetically.
10. Add all measures from [`dax_measures.md`](dax_measures.md).

---

## Step 3: Build the 3 Main Report Pages

### Page 1: `Overview`
- **Title & Subtitle:** *"Hotel Booking & Cancellation Overview (Synthetic Data, Seed 2027)"*
- **Slicers (Top Bar):**
  - `dim_property[property_name]` (Dropdown / Tile)
  - `dim_calendar[year]` (Tile: 2023, 2024, 2025)
  - `fact_reservations[deposit_type]` (Dropdown)
- **4 KPI Cards:**
  - `Total Clean Reservations` (`58,440` unfiltered)
  - `Cancellation Rate` (`27.24%` unfiltered)
  - `ADR (Checked-Out Only)` (`$191.92` unfiltered)
  - `Realised Revenue` (`$26.08M` unfiltered)
- **Visual 1 (Line & Stacked Column Chart):** X-axis = `Arrival Calendar` hierarchy (**Year > Quarter > Month** drill-down enabled!), Column Y = `Total Clean Reservations`, Line Y = `Cancellation Rate`.
- **Visual 2 (Clustered Bar Chart):** `dim_property[property_name]` vs `Realised Revenue` and `Revenue Lost to Cancellations`.

### Page 2: `Source and Lead Time`
- **Slicers:** `dim_source[channel_group]`, `fact_reservations[stay_length_band]`, `dim_calendar[year]`.
- **Visual 1 (Clustered Bar Chart):** `dim_source[source_name]` vs `Cancellation Rate` (highlights `Online Travel Agent` at `36.05%` vs `Walk-In / Phone` at `8.35%`).
- **Visual 2 (Table / Matrix):** `dim_source[source_name]` with `Total Clean Reservations`, `Cancellation Rate`, `Realised Revenue`, `Net Channel Revenue (After Commission)`, `ADR (Checked-Out Only)`.
- **Visual 3 (Line & Column Chart):** X-axis = `fact_reservations[lead_time_band]`, Column Y = `Revenue Lost to Cancellations`, Line Y = `Cancellation Rate`.

### Page 3: `High-Risk Bookings`
- **Slicers:** `dim_property[property_name]`, `dim_source[source_name]`, `fact_reservations[customer_type]`.
- **Visual 1 (Matrix Heatmap):** Rows = `dim_property[property_name]`, Columns = `fact_reservations[deposit_type]`, Values = `Cancellation Rate` (with conditional background color formatting).
- **Visual 2 (Bar Chart):** `dim_customer[is_repeat_guest]` and `previous_cancellations > 0` vs `Cancellation Rate`.
- **Visual 3 (High-Risk Segment Table):** Columns: `lead_time_band`, `source_name`, `deposit_type`, `customer_type`, `previous_cancellations > 0`, `Total Clean Reservations`, `Cancellation Rate`, `Cancel Rate vs Baseline (pp)`, `Revenue Lost to Cancellations`. Visual-level filter: `Total Clean Reservations >= 50`.

---

## Step 4: Configure the Drill-Through Page (`Reservation Details`)
1. Create a 4th hidden page named **`Reservation Details`**.
2. In **Visualizations -> Drill through**, add fields:
   - `dim_source[source_name]`
   - `fact_reservations[lead_time_band]`
   - `fact_reservations[deposit_type]`
   - `dim_property[property_name]`
3. Add a **Back button** (automatically created by Power BI) and a detailed **Table visual** showing:
   `reservation_id`, `property_name`, `source_name`, `booking_date`, `arrival_date`, `lead_time_days`, `nights`, `deposit_type`, `customer_type`, `previous_cancellations`, `daily_rate`, `reservation_status`, `cancellation_date`.
4. Test by right-clicking any high-risk row on Page 3 or channel bar on Page 2 -> **Drill through -> Reservation Details**.

---

## Step 5: Verify Against `reports/reconciliation.csv`
1. Clear all slicers and inspect your **Page 2** Channel & Lead-Time Band tables and **Page 1** Month drill-down.
2. Confirm every monthly, channel, and lead-time band `Cancellation Rate` matches `reports/reconciliation.csv` to 2–4 decimal places (e.g., `Online Travel Agent` = `36.05%`, `121+ days` = `47.33%`, `2025-07` = `29.84%`).
3. Save the file as `powerbi/hotel_bookings_dashboard.pbix`.
