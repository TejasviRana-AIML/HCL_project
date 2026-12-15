"""
Data Cleaning, Quarantine, Feature Engineering, and Star-Schema Builder (Project 20).

Reads data/raw/reservations_raw.csv, performs deterministic cleaning without silent
row drops, logs every rule to reports/data_quality_log.csv, writes removed duplicates
and quarantined rows to data/clean/, engineers Python lead-time and stay features,
and exports the 6-table Star Schema to data/clean/.

Invariant enforced:
    raw_rows == clean_rows + duplicate_rows + quarantined_rows
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple
import numpy as np
import pandas as pd


CANONICAL_CUSTOMER_TYPE = {
    "transient": "Transient",
    "transient-party": "Transient-Party",
    "contract": "Contract",
    "group": "Group",
}

CANONICAL_MEAL_PLAN = {
    "bb": "BB",
    "hb": "HB",
    "fb": "FB",
    "sc": "SC",
}

CANONICAL_DEPOSIT_TYPE = {
    "no deposit": "No Deposit",
    "non refund": "Non Refund",
    "refundable": "Refundable",
}

CANONICAL_STATUS = {
    "checked-out": "Checked-Out",
    "cancelled": "Cancelled",
    "no-show": "No-Show",
}


def assign_lead_time_band(days: pd.Series) -> pd.Series:
    """Bin lead_time_days into the 5 project bands."""
    bins = [-1, 3, 14, 45, 120, 10_000]
    labels = ["0-3 days", "4-14 days", "15-45 days", "46-120 days", "121+ days"]
    return pd.cut(days, bins=bins, labels=labels).astype(str)


def assign_stay_length_band(nights: pd.Series) -> pd.Series:
    """Bin nights into stay_length_band categories."""
    bins = [0, 2, 5, 10, 10_000]
    labels = ["1-2 nights", "3-5 nights", "6-10 nights", "11+ nights"]
    return pd.cut(nights, bins=bins, labels=labels).astype(str)


def _standardize_text_series(series: pd.Series, mapping: dict[str, str] | None = None) -> tuple[pd.Series, pd.Series]:
    """Trim whitespace and normalize casing; return (cleaned_series, changed_mask)."""
    orig = series.fillna("").astype(str)
    stripped = orig.str.strip().str.replace(r"\s+", " ", regex=True)
    if mapping is not None:
        cleaned = pd.Series(
            np.where(stripped.str.lower().isin(mapping.keys()), stripped.str.lower().map(mapping), stripped),
            index=series.index,
            dtype="object",
        )
    else:
        # Title-case country names nicely while keeping blanks empty
        cleaned = stripped.map(lambda v: v.title() if v else "")
    changed = (series.notna()) & (orig != cleaned)
    return cleaned, changed


def clean_reservations(
    raw_df: pd.DataFrame,
    valid_property_ids: set[int] | None = None,
    valid_room_ids: set[int] | None = None,
    valid_source_ids: set[int] | None = None,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Clean raw reservation DataFrame and return:
        (clean_df, duplicates_df, quarantined_df, dq_log_df)

    Can be called directly in unit tests with small DataFrames.
    """
    df = raw_df.copy()
    dq_records: list[dict[str, object]] = []

    # 1. Remove duplicate reservation_id rows (keep first occurrence)
    dup_mask = df.duplicated(subset=["reservation_id"], keep="first")
    duplicates_df = df.loc[dup_mask].copy()
    dedup_df = df.loc[~dup_mask].copy().reset_index(drop=True)
    dq_records.append({
        "issue": "duplicate_reservation_id",
        "rule_applied": "Keep first reservation_id; move duplicates to duplicates_removed.csv",
        "rows_affected": int(len(duplicates_df)),
    })

    # 2. Standardize inconsistent text (trim + canonical casing)
    text_changed_any = pd.Series(False, index=dedup_df.index)
    for col, mapping in [
        ("customer_type", CANONICAL_CUSTOMER_TYPE),
        ("meal_plan", CANONICAL_MEAL_PLAN),
        ("deposit_type", CANONICAL_DEPOSIT_TYPE),
        ("reservation_status", CANONICAL_STATUS),
        ("country", None),
    ]:
        if col in dedup_df.columns:
            cleaned_col, changed_col = _standardize_text_series(dedup_df[col], mapping)
            dedup_df[col] = cleaned_col
            text_changed_any = text_changed_any | changed_col

    dq_records.append({
        "issue": "inconsistent_text",
        "rule_applied": "Trim extra spaces and normalize canonical casing across text fields",
        "rows_affected": int(text_changed_any.sum()),
    })

    # 3. Handle missing country (impute 'Unknown', never drop)
    missing_country_mask = dedup_df["country"].isna() | (dedup_df["country"].astype(str).str.strip() == "") | (dedup_df["country"].astype(str).str.lower() == "nan")
    dedup_df.loc[missing_country_mask, "country"] = "Unknown"
    dq_records.append({
        "issue": "missing_country",
        "rule_applied": "Impute missing or blank country as 'Unknown' (0 rows dropped)",
        "rows_affected": int(missing_country_mask.sum()),
    })

    # 4. Parse dates and compute lead_time_days = arrival_date - booking_date
    booking_dt = pd.to_datetime(dedup_df["booking_date"], errors="coerce")
    arrival_dt = pd.to_datetime(dedup_df["arrival_date"], errors="coerce")
    cancel_raw = dedup_df["cancellation_date"].replace("", np.nan)
    cancel_dt = pd.to_datetime(cancel_raw, errors="coerce")

    nights_num = pd.to_numeric(dedup_df["nights"], errors="coerce")
    rate_num = pd.to_numeric(dedup_df["daily_rate"], errors="coerce")
    computed_lt = (arrival_dt - booking_dt).dt.days

    # 5. Quarantine invalid rows with mutually exclusive priority reason codes
    reason = pd.Series("", index=dedup_df.index, dtype="object")

    m_zero_night = nights_num.isna() | (nights_num <= 0)
    reason = np.where((reason == "") & m_zero_night, "zero_night_stay", reason)

    m_neg_lt = computed_lt.isna() | (computed_lt < 0)
    reason = np.where((reason == "") & m_neg_lt, "negative_lead_time", reason)

    m_bad_rate = rate_num.isna() | (rate_num <= 0) | (rate_num > 2000)
    reason = np.where((reason == "") & m_bad_rate, "invalid_daily_rate", reason)

    m_bad_cancel = (
        ((dedup_df["reservation_status"] == "Cancelled") & (cancel_dt.isna() | (cancel_dt > arrival_dt) | (cancel_dt < booking_dt)))
        | ((dedup_df["reservation_status"] != "Cancelled") & cancel_dt.notna())
    )
    reason = np.where((reason == "") & m_bad_cancel, "invalid_cancellation_date", reason)

    # Optional FK validation when reference IDs are provided
    m_orphan_fk = pd.Series(False, index=dedup_df.index)
    if valid_property_ids is not None:
        m_orphan_fk = m_orphan_fk | ~dedup_df["property_id"].isin(valid_property_ids)
    if valid_room_ids is not None:
        m_orphan_fk = m_orphan_fk | ~dedup_df["room_id"].isin(valid_room_ids)
    if valid_source_ids is not None:
        m_orphan_fk = m_orphan_fk | ~dedup_df["source_id"].isin(valid_source_ids)
    reason = np.where((reason == "") & m_orphan_fk, "orphan_foreign_key", reason)

    reason_series = pd.Series(reason, index=dedup_df.index)
    q_mask = reason_series != ""

    quarantined_df = dedup_df.loc[q_mask].copy()
    quarantined_df["quarantine_reason"] = reason_series.loc[q_mask]

    for r_code, rule_desc in [
        ("zero_night_stay", "Quarantine rows with nights <= 0 or null"),
        ("negative_lead_time", "Quarantine rows where arrival_date < booking_date"),
        ("invalid_daily_rate", "Quarantine rows with daily_rate <= 0, null, or > 2000"),
        ("invalid_cancellation_date", "Quarantine inconsistent cancellation_date vs status/arrival"),
        ("orphan_foreign_key", "Quarantine rows with missing dimension key"),
    ]:
        cnt = int((quarantined_df["quarantine_reason"] == r_code).sum())
        if cnt > 0 or r_code != "orphan_foreign_key":
            dq_records.append({
                "issue": r_code,
                "rule_applied": rule_desc,
                "rows_affected": cnt,
            })

    # 6. Build clean dataset with derived Python features
    clean_df = dedup_df.loc[~q_mask].copy().reset_index(drop=True)
    clean_booking_dt = booking_dt.loc[~q_mask].reset_index(drop=True)
    clean_arrival_dt = arrival_dt.loc[~q_mask].reset_index(drop=True)
    clean_cancel_dt = cancel_dt.loc[~q_mask].reset_index(drop=True)

    clean_df["booking_date"] = clean_booking_dt.dt.strftime("%Y-%m-%d")
    clean_df["arrival_date"] = clean_arrival_dt.dt.strftime("%Y-%m-%d")
    clean_df["cancellation_date"] = clean_cancel_dt.dt.strftime("%Y-%m-%d").fillna("")
    clean_df["lead_time_days"] = (clean_arrival_dt - clean_booking_dt).dt.days.astype(int)
    clean_df["nights"] = pd.to_numeric(clean_df["nights"]).astype(int)
    clean_df["daily_rate"] = pd.to_numeric(clean_df["daily_rate"]).round(2)

    # Required Python lead-time and stay features
    clean_df["lead_time_band"] = assign_lead_time_band(clean_df["lead_time_days"])
    clean_df["booking_month"] = clean_booking_dt.dt.strftime("%Y-%m")
    clean_df["arrival_month"] = clean_arrival_dt.dt.strftime("%Y-%m")
    clean_df["is_weekend_arrival"] = (clean_arrival_dt.dt.day_of_week >= 5).astype(int)
    clean_df["stay_length_band"] = assign_stay_length_band(clean_df["nights"])

    # Strict accounting assertion
    assert len(raw_df) == len(clean_df) + len(duplicates_df) + len(quarantined_df), (
        f"Row accounting mismatch: {len(raw_df)} != {len(clean_df)} + {len(duplicates_df)} + {len(quarantined_df)}"
    )
    assert clean_df["reservation_id"].is_unique, "Duplicate reservation_id found in clean_df"

    dq_log_df = pd.DataFrame(dq_records, columns=["issue", "rule_applied", "rows_affected"])
    return clean_df, duplicates_df, quarantined_df, dq_log_df


def build_star_schema_dimensions(
    clean_df: pd.DataFrame,
    dim_property: pd.DataFrame,
    dim_room: pd.DataFrame,
    dim_source: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build dim_customer and dim_calendar from clean_df without orphan keys."""
    # dim_customer: one row per unique customer_id in clean_df
    cust_counts = clean_df.groupby("customer_id")["reservation_id"].count().rename("booking_count")

    def _pick_country(s: pd.Series) -> str:
        known = s[s != "Unknown"]
        return str(known.iloc[0]) if len(known) > 0 else "Unknown"

    dim_customer = (
        clean_df.groupby("customer_id", as_index=False)
        .agg(
            country=("country", _pick_country),
            customer_type=("customer_type", lambda s: s.mode().iloc[0]),
        )
        .merge(cust_counts, on="customer_id", how="left")
    )
    dim_customer["is_repeat_guest"] = (dim_customer["booking_count"] > 1).astype(int)
    dim_customer = dim_customer[["customer_id", "country", "customer_type", "is_repeat_guest"]]

    # dim_calendar: full continuous date range covering all booking & arrival dates
    min_date = min(pd.to_datetime(clean_df["booking_date"]).min(), pd.to_datetime(clean_df["arrival_date"]).min())
    max_date = max(pd.to_datetime(clean_df["booking_date"]).max(), pd.to_datetime(clean_df["arrival_date"]).max())
    all_dates = pd.date_range(min_date, max_date, freq="D")

    dim_calendar = pd.DataFrame({
        "date_key": all_dates.strftime("%Y-%m-%d"),
        "year": all_dates.year,
        "quarter": all_dates.quarter,
        "quarter_label": [f"Q{q}" for q in all_dates.quarter],
        "month_num": all_dates.month,
        "month_name": all_dates.strftime("%B"),
        "year_month": all_dates.strftime("%Y-%m"),
        "day_of_week": all_dates.strftime("%A"),
        "is_weekend": (all_dates.day_of_week >= 5).astype(int),
    })

    # Verify zero orphan keys
    assert set(clean_df["property_id"]).issubset(set(dim_property["property_id"]))
    assert set(clean_df["room_id"]).issubset(set(dim_room["room_id"]))
    assert set(clean_df["source_id"]).issubset(set(dim_source["source_id"]))
    assert set(clean_df["customer_id"]).issubset(set(dim_customer["customer_id"]))
    assert set(clean_df["booking_date"]).issubset(set(dim_calendar["date_key"]))
    assert set(clean_df["arrival_date"]).issubset(set(dim_calendar["date_key"]))

    return dim_customer, dim_calendar


def run_cleaning_pipeline(project_root: Path) -> None:
    """Execute full cleaning pipeline and persist Star Schema + audit logs."""
    raw_dir = project_root / "data" / "raw"
    clean_dir = project_root / "data" / "clean"
    reports_dir = project_root / "reports"
    clean_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(raw_dir / "reservations_raw.csv")
    dim_property = pd.read_csv(raw_dir / "dim_property_ref.csv")
    dim_room = pd.read_csv(raw_dir / "dim_room_ref.csv")
    dim_source = pd.read_csv(raw_dir / "dim_source_ref.csv")

    clean_df, dup_df, quarantine_df, dq_log_df = clean_reservations(
        raw_df,
        valid_property_ids=set(dim_property["property_id"]),
        valid_room_ids=set(dim_room["room_id"]),
        valid_source_ids=set(dim_source["source_id"]),
    )

    dim_customer, dim_calendar = build_star_schema_dimensions(
        clean_df, dim_property, dim_room, dim_source
    )

    # Save Star Schema tables and audit outputs
    clean_df.to_csv(clean_dir / "fact_reservations.csv", index=False)
    dim_property.to_csv(clean_dir / "dim_property.csv", index=False)
    dim_customer.to_csv(clean_dir / "dim_customer.csv", index=False)
    dim_room.to_csv(clean_dir / "dim_room.csv", index=False)
    dim_source.to_csv(clean_dir / "dim_source.csv", index=False)
    dim_calendar.to_csv(clean_dir / "dim_calendar.csv", index=False)

    dup_df.to_csv(clean_dir / "duplicates_removed.csv", index=False)
    quarantine_df.to_csv(clean_dir / "quarantined_reservations.csv", index=False)
    dq_log_df.to_csv(reports_dir / "data_quality_log.csv", index=False)

    print(f"Raw rows        : {len(raw_df):,}")
    print(f"Clean rows      : {len(clean_df):,}")
    print(f"Duplicates      : {len(dup_df):,}")
    print(f"Quarantined     : {len(quarantine_df):,}")
    print(f"Accounting check: {len(clean_df) + len(dup_df) + len(quarantine_df):,} == {len(raw_df):,}")
    print(f"Saved DQ log    : {reports_dir / 'data_quality_log.csv'}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    run_cleaning_pipeline(root)
