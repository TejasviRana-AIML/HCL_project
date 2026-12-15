# Executive Insights Summary — Project 20: Hotel Booking and Cancellation Analysis

> **Synthetic Data Disclaimer:** All numbers below come directly from running the verified Python and SQLite pipelines on **100% synthetic** booking records (`seed = 2027`, Jan 2023 – Dec 2025). These findings illustrate the analytical methodology rather than real-world hotel performance.

---

## 1. Portfolio Snapshot (Clean Dataset: 58,440 Reservations)

| KPI | Observed Value | Formula / Rule |
| :--- | ---: | :--- |
| **Total Clean Reservations** | **58,440** | `61,500` raw minus `1,500` duplicates minus `1,560` quarantined |
| **Checked-Out Reservations** | **40,993** (`70.15%`) | Completed stays |
| **Cancelled Reservations** | **15,919** (`27.24%`) | `15,919 / 58,440 = 0.272399` |
| **No-Show Reservations** | **1,528** (`2.61%`) | `1,528 / 58,440 = 0.026146` |
| **Average Lead Time** | **46.20 days** | Mean of `arrival_date - booking_date` |
| **Average Length of Stay** | **3.42 nights** | Mean of `nights` (clean `nights >= 1`) |
| **ADR (Checked-Out Only)** | **$191.92** | `SUM(daily_rate * nights) / SUM(nights)` on `Checked-Out` only |
| **Realised Revenue** | **$26,083,318.14** | `SUM(daily_rate * nights)` on `Checked-Out` only |
| **Revenue Lost to Cancellations** | **$11,681,324.04** | `SUM(daily_rate * nights)` on `Cancelled` rows |

---

## 2. Answers to the 5 Business Questions

### Q1. Seasonality & Property Volume
- **Peak vs. Off-Peak Demand:** Summer (June–August) and December holidays consistently bring `1,867` to `2,129` reservations per month with Checked-Out ADRs between `$205.43` and `$215.00`, compared with `1,107` to `1,243` reservations in January–February (ADRs `$178.12–$184.03`).
- **Monthly Cancellation Range:** Across the 36 months, cancellation rate peaked in **`2025-07`** at **29.84%** (`635 / 2,128`, losing `$507,540.05`) and hit its lowest point in **`2025-11`** at **24.67%** (`356 / 1,443`).
- **Property Breakdown:** `Resort Hotel` shows the highest `No Deposit` cancellation rate (**37.34%**) and highest Checked-Out ADR (**$216.29**), `City Hotel` sits in the middle (**31.44%** `No Deposit` cancel rate, **$173.23** ADR), and `Airport Hotel` is lowest (**20.50%** `No Deposit` cancel rate, **$154.91** ADR).

### Q2. Lead-Time Impact
- Cancellation probability rises monotonically with booking lead time:
  - `0-3 days`: **10.36%** (`439 / 4,238`, `$170,041.97` lost)
  - `4-14 days`: **15.44%** (`1,917 / 12,417`, `$870,852.53` lost)
  - `15-45 days`: **24.86%** (`4,930 / 19,835`, `$3,069,265.95` lost)
  - `46-120 days`: **37.30%** (`6,526 / 17,498`, **$5,387,512.86** lost — largest revenue loss bucket)
  - `121+ days`: **47.33%** (`2,107 / 4,452`, `$2,183,650.73` lost)

### Q3. Booking Channel Performance
- **Online Travel Agent (OTA)** drives the highest volume (`25,964` bookings) and `$10,073,946.86` gross realised revenue, but suffers a **36.05%** cancellation rate and an **18%** commission cost (netting **$8,260,636.43**).
- **Direct Website** delivers `13,827` bookings at a much lower **20.99%** cancellation rate and `0%` commission (**$6,691,695.37** net).
- **Corporate** (`18.17%` cancel rate, `$3,897,178.44` net) and **Walk-In / Phone** (**8.35%** cancel rate, `$2,379,023.74` net) are the most reliable channels.

### Q4. Deposit Policy & Guest Loyalty
- Switching from `No Deposit` to `Non Refund` cuts cancellation rates by **~20 percentage points** across all three properties:
  - Airport Hotel: `20.50%` -> **5.70%**
  - City Hotel: `31.44%` -> **11.37%**
  - Resort Hotel: `37.34%` -> **16.00%**
- Guests with **no prior cancellations** and **repeat stays** cancel at **22.39%** (`9,121 / 40,732`), whereas guests with **`previous_cancellations > 0`** cancel at **50.27%** (repeat) to **52.04%** (first-time).

### Q5. High-Risk Booking Profile (Acceptance Criteria)
- **Highest-Risk Segment (`n >= 50`):**
  - **Profile:** `121+ days` lead time + `Online Travel Agent` + `No Deposit` + `Transient` customer + `Prior Cancel >= 1`
  - **Volume & Rate:** **147 reservations**, **129 cancelled** -> **87.76%** (`0.877551`) cancellation rate vs **27.24%** (`0.272399`) overall (**+60.52 percentage points** above baseline), losing **$140,471.94**.
- **Runner-Up High-Volume Risk Cluster:**
  - `46-120 days` + `Online Travel Agent` + `No Deposit` + `Transient` + `Prior Cancel >= 1`: **503 reservations**, **392 cancelled** -> **77.93%** cancellation rate, losing **$303,681.23**.

---

## 3. Recommended Actions
1. **Enforce Deposit Gates on High-Risk OTA Bookings:** Require `Non Refund` or partial 1-night prepayment when `lead_time_days >= 46` on OTA `No Deposit` bookings—especially for guests with `previous_cancellations >= 1`.
2. **Incentivize Direct Channel Migration:** Offer value-added direct perks (e.g., `BB` breakfast or room-upgrade priority) to convert repeat guests away from `18%`-commission OTA channels.
3. **Proactive T-30 / T-7 Re-Confirmation & Controlled Overbooking:** Run automated re-confirmation outreach 30 days and 7 days before arrival in peak months (June–August, December) to recapture cancelled inventory early.

---

## 4. Verification Status Note
- **Python vs. SQLite SQL:** Reconciled across all `46` slices (`36` months, `5` channels, `5` lead-time bands) in [`reconciliation.csv`](reconciliation.csv) with `0.00000000` maximum difference.
- **Oracle SQL & Power BI / Excel:** Oracle scripts (`sql/oracle/`) and Power BI DAX/guide (`powerbi/`) are prepared; **Excel pivot verification is pending manual build by the student** (a Python script is not counted as an Excel check).
