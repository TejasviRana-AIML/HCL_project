-- Oracle Analytical Views for Project 20
-- ORACLE DIFFERENCE: Uses CREATE OR REPLACE VIEW (SQLite only supports DROP VIEW IF EXISTS + CREATE VIEW),
-- NVL() instead of COALESCE(), and TO_CHAR(date, 'YYYY-MM') for date formatting.

CREATE OR REPLACE VIEW v_clean_booking_kpis AS
SELECT
    f.reservation_id,
    p.property_name,
    s.source_name,
    s.channel_group,
    s.commission_pct,
    r.room_type,
    cu.is_repeat_guest,
    c.year AS arrival_year,
    c.quarter_label AS arrival_quarter,
    c.year_month AS arrival_month,
    f.lead_time_days,
    f.lead_time_band,
    f.nights,
    f.stay_length_band,
    f.deposit_type,
    f.customer_type,
    f.previous_cancellations,
    f.daily_rate,
    f.reservation_status,
    CASE WHEN f.reservation_status = 'Cancelled' THEN 1 ELSE 0 END AS is_cancelled,
    CASE WHEN f.reservation_status = 'Checked-Out' THEN f.daily_rate * f.nights ELSE 0 END AS realised_revenue,
    CASE WHEN f.reservation_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END AS lost_revenue_cancelled,
    CASE WHEN f.reservation_status = 'Checked-Out' THEN f.nights ELSE 0 END AS checked_out_nights
FROM fact_reservations f
JOIN dim_property p  ON f.property_id = p.property_id
JOIN dim_source   s  ON f.source_id   = s.source_id
JOIN dim_room     r  ON f.room_id     = r.room_id
JOIN dim_customer cu ON f.customer_id = cu.customer_id
JOIN dim_calendar c  ON f.arrival_date = c.date_key;

CREATE OR REPLACE VIEW v_monthly_cancellation_summary AS
SELECT
    arrival_month,
    COUNT(*) AS total_reservations,
    SUM(is_cancelled) AS cancelled_reservations,
    ROUND(SUM(is_cancelled) / COUNT(*), 6) AS cancellation_rate,
    ROUND(SUM(realised_revenue), 2) AS realised_revenue,
    ROUND(SUM(lost_revenue_cancelled), 2) AS lost_revenue_cancelled,
    -- ORACLE DIFFERENCE: NULLIF avoids ORA-01476 divisor is equal to zero.
    ROUND(SUM(realised_revenue) / NULLIF(SUM(checked_out_nights), 0), 2) AS adr_checked_out
FROM v_clean_booking_kpis
GROUP BY arrival_month;

CREATE OR REPLACE VIEW v_high_risk_profiles AS
SELECT
    lead_time_band,
    source_name,
    deposit_type,
    customer_type,
    CASE WHEN previous_cancellations > 0 THEN 'Prior Cancel >= 1' ELSE 'Prior Cancel = 0' END AS prior_cancel_status,
    COUNT(*) AS reservation_count,
    SUM(is_cancelled) AS cancelled_count,
    ROUND(SUM(is_cancelled) / COUNT(*), 6) AS segment_cancel_rate,
    ROUND(SUM(lost_revenue_cancelled), 2) AS lost_revenue_cancelled
FROM v_clean_booking_kpis
GROUP BY
    lead_time_band,
    source_name,
    deposit_type,
    customer_type,
    CASE WHEN previous_cancellations > 0 THEN 'Prior Cancel >= 1' ELSE 'Prior Cancel = 0' END
HAVING COUNT(*) >= 50;
