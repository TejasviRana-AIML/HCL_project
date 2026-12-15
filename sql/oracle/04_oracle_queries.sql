-- Oracle Business Queries (7 Queries matching sql/queries_sqlite.sql)
-- ORACLE DIFFERENCE notes highlight every syntax change vs SQLite:
--   1. Integer division in Oracle returns a float automatically (no need for 1.0 * ...).
--   2. String concatenation uses || (same as SQLite), but GROUP BY requires full expressions rather than column aliases.
--   3. FETCH FIRST 15 ROWS ONLY replaces SQLite LIMIT 15.

-- Q1: Monthly Cancellation Rate, Revenue, Checked-Out ADR, and MoM Change (LAG)
WITH monthly_stats AS (
    SELECT
        c.year_month AS arrival_month,
        COUNT(*) AS total_reservations,
        SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_reservations,
        SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN 1 ELSE 0 END) AS checked_out_reservations,
        ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 6) AS cancellation_rate,
        ROUND(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END), 2) AS realised_revenue,
        ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END), 2) AS lost_revenue_cancelled,
        ROUND(
            SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END)
            / NULLIF(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.nights ELSE 0 END), 0),
            2
        ) AS adr_checked_out
    FROM fact_reservations f
    JOIN dim_calendar c ON f.arrival_date = c.date_key
    GROUP BY c.year_month
)
SELECT
    arrival_month,
    total_reservations,
    cancelled_reservations,
    checked_out_reservations,
    cancellation_rate,
    ROUND(cancellation_rate - LAG(cancellation_rate) OVER (ORDER BY arrival_month), 6) AS mom_cancel_rate_diff,
    realised_revenue,
    lost_revenue_cancelled,
    adr_checked_out
FROM monthly_stats
ORDER BY arrival_month;

-- Q2: Channel Performance & Net Realised Revenue
SELECT
    s.source_name,
    s.channel_group,
    s.commission_pct,
    COUNT(*) AS total_reservations,
    SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_reservations,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 6) AS cancellation_rate,
    ROUND(AVG(f.lead_time_days), 2) AS avg_lead_time_days,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END), 2) AS realised_revenue,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights * (1 - s.commission_pct / 100) ELSE 0 END), 2) AS net_revenue_after_commission,
    ROUND(
        SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END)
        / NULLIF(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.nights ELSE 0 END), 0),
        2
    ) AS adr_checked_out
FROM fact_reservations f
JOIN dim_source s ON f.source_id = s.source_id
GROUP BY s.source_id, s.source_name, s.channel_group, s.commission_pct
ORDER BY cancellation_rate DESC;

-- Q3: Lead-Time Band Analysis
-- ORACLE DIFFERENCE: Repeat CASE expression in ORDER BY/GROUP BY or wrap in subquery since Oracle forbids alias inside GROUP BY.
SELECT
    f.lead_time_band,
    CASE f.lead_time_band
        WHEN '0-3 days' THEN 1
        WHEN '4-14 days' THEN 2
        WHEN '15-45 days' THEN 3
        WHEN '46-120 days' THEN 4
        ELSE 5
    END AS band_order,
    COUNT(*) AS total_reservations,
    SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_reservations,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 6) AS cancellation_rate,
    ROUND(AVG(f.lead_time_days), 2) AS avg_lead_time_days,
    ROUND(AVG(f.nights), 2) AS avg_nights,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END), 2) AS lost_revenue_cancelled,
    ROUND(
        SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END)
        / NULLIF(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.nights ELSE 0 END), 0),
        2
    ) AS adr_checked_out
FROM fact_reservations f
GROUP BY f.lead_time_band
ORDER BY band_order;

-- Q4: Property and Deposit Policy Comparison
SELECT
    p.property_name,
    f.deposit_type,
    COUNT(*) AS total_reservations,
    SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_reservations,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 6) AS cancellation_rate,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END), 2) AS realised_revenue,
    ROUND(
        SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END)
        / NULLIF(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.nights ELSE 0 END), 0),
        2
    ) AS adr_checked_out
FROM fact_reservations f
JOIN dim_property p ON f.property_id = p.property_id
GROUP BY p.property_name, f.deposit_type
ORDER BY p.property_name, cancellation_rate DESC;

-- Q5: Repeat Guest Loyalty vs Prior Cancellations
-- ORACLE DIFFERENCE: GROUP BY repeats the CASE expressions (Oracle does not allow SELECT aliases in GROUP BY).
SELECT
    CASE WHEN cu.is_repeat_guest = 1 THEN 'Repeat Guest' ELSE 'First-Time Guest' END AS guest_loyalty_segment,
    CASE WHEN f.previous_cancellations > 0 THEN 'Has Prior Cancellations' ELSE 'No Prior Cancellations' END AS prior_cancel_flag,
    COUNT(*) AS total_reservations,
    SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_reservations,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 6) AS cancellation_rate,
    ROUND(AVG(f.lead_time_days), 2) AS avg_lead_time_days,
    ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END), 2) AS lost_revenue_cancelled
FROM fact_reservations f
JOIN dim_customer cu ON f.customer_id = cu.customer_id
GROUP BY
    CASE WHEN cu.is_repeat_guest = 1 THEN 'Repeat Guest' ELSE 'First-Time Guest' END,
    CASE WHEN f.previous_cancellations > 0 THEN 'Has Prior Cancellations' ELSE 'No Prior Cancellations' END
ORDER BY cancellation_rate DESC;

-- Q6: High-Risk Booking Profile vs Overall Baseline
-- ORACLE DIFFERENCE: Uses FETCH FIRST 15 ROWS ONLY instead of LIMIT 15.
WITH overall_baseline AS (
    SELECT
        SUM(CASE WHEN reservation_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS overall_cancel_rate
    FROM fact_reservations
),
segment_profiles AS (
    SELECT
        f.lead_time_band,
        s.source_name,
        f.deposit_type,
        f.customer_type,
        CASE WHEN f.previous_cancellations > 0 THEN 'Prior Cancel >= 1' ELSE 'Prior Cancel = 0' END AS prior_cancel_status,
        COUNT(*) AS reservation_count,
        SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_count,
        SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS segment_cancel_rate,
        ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END), 2) AS lost_revenue_cancelled
    FROM fact_reservations f
    JOIN dim_source s ON f.source_id = s.source_id
    GROUP BY
        f.lead_time_band,
        s.source_name,
        f.deposit_type,
        f.customer_type,
        CASE WHEN f.previous_cancellations > 0 THEN 'Prior Cancel >= 1' ELSE 'Prior Cancel = 0' END
    HAVING COUNT(*) >= 50
)
SELECT
    sp.lead_time_band,
    sp.source_name,
    sp.deposit_type,
    sp.customer_type,
    sp.prior_cancel_status,
    sp.reservation_count,
    sp.cancelled_count,
    ROUND(sp.segment_cancel_rate, 6) AS segment_cancel_rate,
    ROUND(ob.overall_cancel_rate, 6) AS overall_cancel_rate,
    ROUND(sp.segment_cancel_rate - ob.overall_cancel_rate, 6) AS rate_vs_overall_diff,
    sp.lost_revenue_cancelled
FROM segment_profiles sp
CROSS JOIN overall_baseline ob
ORDER BY sp.segment_cancel_rate DESC, sp.reservation_count DESC
FETCH FIRST 15 ROWS ONLY;

-- Q7: Quarterly Property Performance with QoQ and YoY LAG
-- ORACLE DIFFERENCE: TO_CHAR(c.year) || '-' || c.quarter_label formats numeric year explicitly for concatenation.
WITH quarterly_prop AS (
    SELECT
        p.property_name,
        c.year,
        c.quarter,
        TO_CHAR(c.year) || '-' || c.quarter_label AS year_quarter,
        COUNT(*) AS total_reservations,
        ROUND(SUM(CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 6) AS cancellation_rate,
        ROUND(SUM(CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END), 2) AS realised_revenue
    FROM fact_reservations f
    JOIN dim_property p ON f.property_id = p.property_id
    JOIN dim_calendar c ON f.arrival_date = c.date_key
    GROUP BY p.property_name, c.year, c.quarter, TO_CHAR(c.year) || '-' || c.quarter_label
)
SELECT
    property_name,
    year_quarter,
    total_reservations,
    cancellation_rate,
    ROUND(cancellation_rate - LAG(cancellation_rate) OVER (PARTITION BY property_name ORDER BY year, quarter), 6) AS qoq_cancel_rate_diff,
    realised_revenue,
    ROUND(realised_revenue - LAG(realised_revenue, 4) OVER (PARTITION BY property_name ORDER BY year, quarter), 2) AS yoy_revenue_diff
FROM quarterly_prop
ORDER BY property_name, year, quarter;
