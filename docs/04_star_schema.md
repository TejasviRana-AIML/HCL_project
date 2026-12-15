# Star-Schema Architecture — Project 20

The analytical warehouse follows a **6-table Star Schema** centered on `fact_reservations` surrounded by five conformed dimension tables: `dim_property`, `dim_customer`, `dim_room`, `dim_source`, and `dim_calendar`.

---

## 1. Visual Diagram (Mermaid ER)

```mermaid
erDiagram
    fact_reservations {
        varchar reservation_id PK
        int property_id FK
        varchar customer_id FK
        int room_id FK
        int source_id FK
        date booking_date FK
        date arrival_date FK
        date cancellation_date
        int lead_time_days
        varchar lead_time_band
        varchar booking_month
        varchar arrival_month
        int is_weekend_arrival
        int nights
        varchar stay_length_band
        int adults
        int children
        varchar country
        varchar customer_type
        varchar meal_plan
        varchar deposit_type
        int previous_cancellations
        int special_requests
        decimal daily_rate
        varchar reservation_status
    }

    dim_property {
        int property_id PK
        varchar property_name
        varchar city
        int star_rating
        int total_rooms
    }

    dim_customer {
        varchar customer_id PK
        varchar country
        varchar customer_type
        int is_repeat_guest
    }

    dim_room {
        int room_id PK
        varchar room_code
        varchar room_type
        int max_occupancy
        decimal base_rate
    }

    dim_source {
        int source_id PK
        varchar source_name
        varchar channel_group
        decimal commission_pct
    }

    dim_calendar {
        date date_key PK
        int year
        int quarter
        varchar quarter_label
        int month_num
        varchar month_name
        varchar year_month
        varchar day_of_week
        int is_weekend
    }

    dim_property ||--o{ fact_reservations : "property_id"
    dim_customer ||--o{ fact_reservations : "customer_id"
    dim_room ||--o{ fact_reservations : "room_id"
    dim_source ||--o{ fact_reservations : "source_id"
    dim_calendar ||--o{ fact_reservations : "arrival_date (active)"
    dim_calendar ||--o{ fact_reservations : "booking_date (role-playing)"
```

---

## 2. Text / ASCII Star-Schema Layout

```text
                      +--------------------+
                      |    dim_property    |
                      |--------------------|
                      | PK property_id     |
                      |    property_name   |
                      |    city            |
                      |    star_rating     |
                      |    total_rooms     |
                      +---------+----------+
                                | 1
                                |
                                | *
+--------------------+   1    +----------------------------+    *   +--------------------+
|    dim_customer    |--------|     fact_reservations      |--------|     dim_room       |
|--------------------|      * |----------------------------| 1      |--------------------|
| PK customer_id     |        | PK reservation_id          |        | PK room_id         |
|    country         |        | FK property_id             |        |    room_code       |
|    customer_type   |        | FK customer_id             |        |    room_type       |
|    is_repeat_guest |        | FK room_id                 |        |    max_occupancy   |
+--------------------+        | FK source_id               |        |    base_rate       |
                              | FK booking_date            |        +--------------------+
+--------------------+   1    | FK arrival_date            |    *   +--------------------+
|     dim_source     |--------|    lead_time_days          |--------|    dim_calendar    |
|--------------------|      * |    lead_time_band          | 1      |--------------------|
| PK source_id       |        |    nights                  |        | PK date_key        |
|    source_name     |        |    daily_rate              |        |    year, quarter   |
|    channel_group   |        |    deposit_type            |        |    month_num       |
|    commission_pct  |        |    reservation_status      |        |    year_month      |
+--------------------+        |    cancellation_date       |        |    is_weekend      |
                              +----------------------------+        +--------------------+
```

---

## 3. Design Notes for Viva Defense

- **Grain of `fact_reservations`:** One row equals **one unique cleaned hotel reservation** (`reservation_id`).
- **Role-Playing Date Dimension (`dim_calendar`):** `arrival_date` is the primary active relationship for monthly cancellation and occupancy reporting (`Year > Quarter > Month` drill-down in Power BI). `booking_date` connects as an inactive relationship (activated via DAX `USERELATIONSHIP` when needed).
- **Referential Integrity:** Every foreign key (`property_id`, `customer_id`, `room_id`, `source_id`, `booking_date`, `arrival_date`) is validated after cleaning so **zero orphan keys** exist.
