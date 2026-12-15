-- SQLite Star-Schema DDL for Project 20: Hotel Booking and Cancellation Analysis
-- Note: Verified directly in Python sqlite3. See sql/oracle/01_oracle_ddl.sql for Oracle SQL version.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_reservations;
DROP TABLE IF EXISTS dim_calendar;
DROP TABLE IF EXISTS dim_source;
DROP TABLE IF EXISTS dim_room;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_property;

CREATE TABLE dim_property (
    property_id   INTEGER PRIMARY KEY,
    property_name TEXT NOT NULL,
    city          TEXT NOT NULL,
    star_rating   INTEGER NOT NULL,
    total_rooms   INTEGER NOT NULL
);

CREATE TABLE dim_customer (
    customer_id     TEXT PRIMARY KEY,
    country         TEXT NOT NULL,
    customer_type   TEXT NOT NULL,
    is_repeat_guest INTEGER NOT NULL CHECK (is_repeat_guest IN (0, 1))
);

CREATE TABLE dim_room (
    room_id       INTEGER PRIMARY KEY,
    room_code     TEXT NOT NULL,
    room_type     TEXT NOT NULL,
    max_occupancy INTEGER NOT NULL,
    base_rate     REAL NOT NULL
);

CREATE TABLE dim_source (
    source_id      INTEGER PRIMARY KEY,
    source_name    TEXT NOT NULL,
    channel_group  TEXT NOT NULL,
    commission_pct REAL NOT NULL
);

CREATE TABLE dim_calendar (
    date_key      TEXT PRIMARY KEY,
    year          INTEGER NOT NULL,
    quarter       INTEGER NOT NULL,
    quarter_label TEXT NOT NULL,
    month_num     INTEGER NOT NULL,
    month_name    TEXT NOT NULL,
    year_month    TEXT NOT NULL,
    day_of_week   TEXT NOT NULL,
    is_weekend    INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
);

CREATE TABLE fact_reservations (
    reservation_id         TEXT PRIMARY KEY,
    property_id            INTEGER NOT NULL,
    customer_id            TEXT NOT NULL,
    room_id                INTEGER NOT NULL,
    source_id              INTEGER NOT NULL,
    booking_date           TEXT NOT NULL,
    arrival_date           TEXT NOT NULL,
    lead_time_days         INTEGER NOT NULL CHECK (lead_time_days >= 0),
    nights                 INTEGER NOT NULL CHECK (nights >= 1),
    adults                 INTEGER NOT NULL,
    children               INTEGER NOT NULL,
    country                TEXT NOT NULL,
    customer_type          TEXT NOT NULL,
    meal_plan              TEXT NOT NULL,
    deposit_type           TEXT NOT NULL,
    previous_cancellations INTEGER NOT NULL,
    special_requests       INTEGER NOT NULL,
    daily_rate             REAL NOT NULL CHECK (daily_rate > 0),
    reservation_status     TEXT NOT NULL CHECK (reservation_status IN ('Checked-Out', 'Cancelled', 'No-Show')),
    cancellation_date      TEXT,
    lead_time_band         TEXT NOT NULL,
    booking_month          TEXT NOT NULL,
    arrival_month          TEXT NOT NULL,
    is_weekend_arrival     INTEGER NOT NULL CHECK (is_weekend_arrival IN (0, 1)),
    stay_length_band       TEXT NOT NULL,
    FOREIGN KEY (property_id)  REFERENCES dim_property(property_id),
    FOREIGN KEY (customer_id)  REFERENCES dim_customer(customer_id),
    FOREIGN KEY (room_id)      REFERENCES dim_room(room_id),
    FOREIGN KEY (source_id)    REFERENCES dim_source(source_id),
    FOREIGN KEY (booking_date) REFERENCES dim_calendar(date_key),
    FOREIGN KEY (arrival_date) REFERENCES dim_calendar(date_key)
);

CREATE INDEX idx_fact_arrival_month ON fact_reservations(arrival_month);
CREATE INDEX idx_fact_source ON fact_reservations(source_id);
CREATE INDEX idx_fact_lead_band ON fact_reservations(lead_time_band);
CREATE INDEX idx_fact_status ON fact_reservations(reservation_status);
