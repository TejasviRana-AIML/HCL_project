-- Oracle SQL Data Load Script & Control Reference for Project 20
-- ORACLE DIFFERENCE: SQLite loads CSVs directly via Python pandas.to_sql;
-- in Oracle, load clean CSVs using SQL Developer Import Wizard, External Tables, or SQL*Loader (sqlldr).

-- Step 1: Load Dimension Tables first (parent keys must exist before fact_reservations)
-- Load order:
--   1. data/clean/dim_property.csv
--   2. data/clean/dim_customer.csv
--   3. data/clean/dim_room.csv
--   4. data/clean/dim_source.csv
--   5. data/clean/dim_calendar.csv  (convert date_key with TO_DATE(:date_key, 'YYYY-MM-DD'))
--   6. data/clean/fact_reservations.csv (convert booking_date, arrival_date, cancellation_date with TO_DATE(..., 'YYYY-MM-DD'))

-- Example SQL*Loader control template for fact_reservations (save as fact_reservations.ctl):
/*
OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/clean/fact_reservations.csv'
INTO TABLE fact_reservations
APPEND
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    reservation_id,
    property_id,
    customer_id,
    room_id,
    source_id,
    booking_date        DATE "YYYY-MM-DD",
    arrival_date        DATE "YYYY-MM-DD",
    lead_time_days,
    nights,
    adults,
    children,
    country,
    customer_type,
    meal_plan,
    deposit_type,
    previous_cancellations,
    special_requests,
    daily_rate,
    reservation_status,
    cancellation_date   DATE "YYYY-MM-DD" NULLIF cancellation_date=BLANKS,
    lead_time_band,
    booking_month,
    arrival_month,
    is_weekend_arrival,
    stay_length_band
)
*/

-- Step 2: Post-Load Verification Queries in Oracle
-- ORACLE DIFFERENCE: Oracle requires FROM DUAL when selecting scalar expressions, though table counts work directly.
SELECT 'dim_property'      AS table_name, COUNT(*) AS row_cnt FROM dim_property
UNION ALL
SELECT 'dim_customer',                    COUNT(*) FROM dim_customer
UNION ALL
SELECT 'dim_room',                        COUNT(*) FROM dim_room
UNION ALL
SELECT 'dim_source',                      COUNT(*) FROM dim_source
UNION ALL
SELECT 'dim_calendar',                    COUNT(*) FROM dim_calendar
UNION ALL
SELECT 'fact_reservations',               COUNT(*) FROM fact_reservations;
