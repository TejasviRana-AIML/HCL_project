-- Oracle SQL Star-Schema DDL for Project 20: Hotel Booking and Cancellation Analysis
-- NOTE: Prepared for Oracle Database 19c/21c+. Executed/verified locally on SQLite (sql/schema.sql);
-- run this file manually in Oracle SQL*Plus / SQL Developer.

-- ORACLE DIFFERENCE: Oracle uses DROP TABLE ... CASCADE CONSTRAINTS (and lacks IF EXISTS before 23c).
BEGIN EXECUTE IMMEDIATE 'DROP TABLE fact_reservations CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_calendar CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_source CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_room CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_customer CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_property CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/

-- ORACLE DIFFERENCE: Uses NUMBER(p,s) and VARCHAR2(n) instead of SQLite INTEGER/TEXT/REAL.
CREATE TABLE dim_property (
    property_id   NUMBER(10)    PRIMARY KEY,
    property_name VARCHAR2(50)  NOT NULL,
    city          VARCHAR2(50)  NOT NULL,
    star_rating   NUMBER(2)     NOT NULL,
    total_rooms   NUMBER(6)     NOT NULL
);

CREATE TABLE dim_customer (
    customer_id     VARCHAR2(16) PRIMARY KEY,
    country         VARCHAR2(60) NOT NULL,
    customer_type   VARCHAR2(30) NOT NULL,
    is_repeat_guest NUMBER(1)    NOT NULL CHECK (is_repeat_guest IN (0, 1))
);

CREATE TABLE dim_room (
    room_id       NUMBER(10)    PRIMARY KEY,
    room_code     VARCHAR2(10)  NOT NULL,
    room_type     VARCHAR2(30)  NOT NULL,
    max_occupancy NUMBER(2)     NOT NULL,
    base_rate     NUMBER(10, 2) NOT NULL
);

CREATE TABLE dim_source (
    source_id      NUMBER(10)   PRIMARY KEY,
    source_name    VARCHAR2(40) NOT NULL,
    channel_group  VARCHAR2(20) NOT NULL,
    commission_pct NUMBER(5, 2) NOT NULL
);

-- ORACLE DIFFERENCE: DATE column stores calendar dates natively instead of ISO TEXT strings.
CREATE TABLE dim_calendar (
    date_key      DATE         PRIMARY KEY,
    year          NUMBER(4)    NOT NULL,
    quarter       NUMBER(1)    NOT NULL,
    quarter_label VARCHAR2(4)  NOT NULL,
    month_num     NUMBER(2)    NOT NULL,
    month_name    VARCHAR2(15) NOT NULL,
    year_month    VARCHAR2(7)  NOT NULL,
    day_of_week   VARCHAR2(15) NOT NULL,
    is_weekend    NUMBER(1)    NOT NULL CHECK (is_weekend IN (0, 1))
);

CREATE TABLE fact_reservations (
    reservation_id         VARCHAR2(20)  PRIMARY KEY,
    property_id            NUMBER(10)    NOT NULL,
    customer_id            VARCHAR2(16)  NOT NULL,
    room_id                NUMBER(10)    NOT NULL,
    source_id              NUMBER(10)    NOT NULL,
    booking_date           DATE          NOT NULL,
    arrival_date           DATE          NOT NULL,
    lead_time_days         NUMBER(6)     NOT NULL CHECK (lead_time_days >= 0),
    nights                 NUMBER(4)     NOT NULL CHECK (nights >= 1),
    adults                 NUMBER(2)     NOT NULL,
    children               NUMBER(2)     NOT NULL,
    country                VARCHAR2(60)  NOT NULL,
    customer_type          VARCHAR2(30)  NOT NULL,
    meal_plan              VARCHAR2(10)  NOT NULL,
    deposit_type           VARCHAR2(20)  NOT NULL,
    previous_cancellations NUMBER(4)     NOT NULL,
    special_requests       NUMBER(4)     NOT NULL,
    daily_rate             NUMBER(10, 2) NOT NULL CHECK (daily_rate > 0),
    reservation_status     VARCHAR2(20)  NOT NULL CHECK (reservation_status IN ('Checked-Out', 'Cancelled', 'No-Show')),
    cancellation_date      DATE          NULL,
    lead_time_band         VARCHAR2(20)  NOT NULL,
    booking_month          VARCHAR2(7)   NOT NULL,
    arrival_month          VARCHAR2(7)   NOT NULL,
    is_weekend_arrival     NUMBER(1)     NOT NULL CHECK (is_weekend_arrival IN (0, 1)),
    stay_length_band       VARCHAR2(20)  NOT NULL,
    CONSTRAINT fk_fact_property     FOREIGN KEY (property_id)  REFERENCES dim_property(property_id),
    CONSTRAINT fk_fact_customer     FOREIGN KEY (customer_id)  REFERENCES dim_customer(customer_id),
    CONSTRAINT fk_fact_room         FOREIGN KEY (room_id)      REFERENCES dim_room(room_id),
    CONSTRAINT fk_fact_source       FOREIGN KEY (source_id)    REFERENCES dim_source(source_id),
    CONSTRAINT fk_fact_booking_dt   FOREIGN KEY (booking_date) REFERENCES dim_calendar(date_key),
    CONSTRAINT fk_fact_arrival_dt   FOREIGN KEY (arrival_date) REFERENCES dim_calendar(date_key)
);

CREATE INDEX idx_ora_fact_arr_month ON fact_reservations(arrival_month);
CREATE INDEX idx_ora_fact_source    ON fact_reservations(source_id);
CREATE INDEX idx_ora_fact_lead_band ON fact_reservations(lead_time_band);
CREATE INDEX idx_ora_fact_status    ON fact_reservations(reservation_status);
