# Power BI DAX Measures — Project 20: Hotel Booking and Cancellation Analysis

Create a blank **Enter Data** table named `_Measures` in Power BI Desktop and add the measures below. All formulas match the verified Python and SQLite KPI definitions.

---

## Core KPI Measures (With One-Line Explanations)

```dax
Total Clean Reservations =
COUNTROWS ( fact_reservations )
```
- **Explanation:** Counts every cleaned reservation row after deduplication and quarantine.

```dax
Checked-Out Reservations =
CALCULATE (
    COUNTROWS ( fact_reservations ),
    fact_reservations[reservation_status] = "Checked-Out"
)
```
- **Explanation:** Counts only completed reservations where the guest actually checked out.

```dax
Cancelled Reservations =
CALCULATE (
    COUNTROWS ( fact_reservations ),
    fact_reservations[reservation_status] = "Cancelled"
)
```
- **Explanation:** Counts reservations whose final status is `Cancelled`.

```dax
No-Show Reservations =
CALCULATE (
    COUNTROWS ( fact_reservations ),
    fact_reservations[reservation_status] = "No-Show"
)
```
- **Explanation:** Counts reservations where the guest neither cancelled in advance nor arrived.

```dax
Cancellation Rate =
DIVIDE ( [Cancelled Reservations], [Total Clean Reservations], 0 )
```
- **Explanation:** Computes the share of clean reservations that were cancelled (`Cancelled / Total Clean`).

```dax
No-Show Rate =
DIVIDE ( [No-Show Reservations], [Total Clean Reservations], 0 )
```
- **Explanation:** Computes the share of clean reservations marked as `No-Show`.

```dax
Average Lead Time (Days) =
AVERAGE ( fact_reservations[lead_time_days] )
```
- **Explanation:** Calculates the mean number of days between `booking_date` and `arrival_date`.

```dax
Average Length of Stay (Nights) =
AVERAGE ( fact_reservations[nights] )
```
- **Explanation:** Calculates the mean number of booked nights across clean reservations.

```dax
Realised Revenue =
CALCULATE (
    SUMX (
        fact_reservations,
        fact_reservations[daily_rate] * fact_reservations[nights]
    ),
    fact_reservations[reservation_status] = "Checked-Out"
)
```
- **Explanation:** Sums earned room revenue strictly for `Checked-Out` reservations only.

```dax
Checked-Out Nights =
CALCULATE (
    SUM ( fact_reservations[nights] ),
    fact_reservations[reservation_status] = "Checked-Out"
)
```
- **Explanation:** Sums total room-nights stayed across `Checked-Out` reservations only.

```dax
ADR (Checked-Out Only) =
DIVIDE ( [Realised Revenue], [Checked-Out Nights], 0 )
```
- **Explanation:** Computes Average Daily Rate using `Checked-Out` bookings only, never `Cancelled` or `No-Show`.

```dax
Revenue Lost to Cancellations =
CALCULATE (
    SUMX (
        fact_reservations,
        fact_reservations[daily_rate] * fact_reservations[nights]
    ),
    fact_reservations[reservation_status] = "Cancelled"
)
```
- **Explanation:** Sums the gross room revenue forfeited on `Cancelled` reservations.

```dax
Net Channel Revenue (After Commission) =
CALCULATE (
    SUMX (
        fact_reservations,
        fact_reservations[daily_rate] * fact_reservations[nights]
            * ( 1 - DIVIDE ( RELATED ( dim_source[commission_pct] ), 100, 0 ) )
    ),
    fact_reservations[reservation_status] = "Checked-Out"
)
```
- **Explanation:** Deducts channel commission from `Checked-Out` revenue to show true net earnings.

```dax
Overall Baseline Cancel Rate =
CALCULATE (
    [Cancellation Rate],
    ALL ( fact_reservations ),
    ALL ( dim_source ),
    ALL ( dim_property )
)
```
- **Explanation:** Holds the fixed `27.24%` portfolio cancellation rate constant for segment comparison.

```dax
Cancel Rate vs Baseline (pp) =
( [Cancellation Rate] - [Overall Baseline Cancel Rate] ) * 100
```
- **Explanation:** Shows how many percentage points above or below the overall average a segment sits.

```dax
MoM Cancel Rate Change (pp) =
VAR PrevMonthRate =
    CALCULATE (
        [Cancellation Rate],
        DATEADD ( dim_calendar[date_key], -1, MONTH )
    )
RETURN
IF ( NOT ISBLANK ( PrevMonthRate ), ( [Cancellation Rate] - PrevMonthRate ) * 100 )
```
- **Explanation:** Tracks the month-over-month percentage-point shift in cancellation rate.
