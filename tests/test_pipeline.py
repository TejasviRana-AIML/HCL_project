"""
Automated Test Suite for Hotel Booking and Cancellation Analysis (Project 20).

Run with: pytest -v
Automatically saves PASS/FAIL per test case to reports/test_results.csv (via conftest.py).
"""

from __future__ import annotations

from pathlib import Path
import sys
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from clean_data import clean_reservations  # noqa: E402
from analyze_bookings import compute_kpis  # noqa: E402


def _make_sample_df() -> pd.DataFrame:
    """Create a minimal valid raw DataFrame for isolated unit tests."""
    return pd.DataFrame([
        {
            "reservation_id": "RES-T01",
            "property_id": 1,
            "customer_id": "CUST-00001",
            "room_id": 1,
            "source_id": 1,
            "booking_date": "2024-05-01",
            "arrival_date": "2024-05-10",
            "lead_time_days": 9,
            "nights": 3,
            "adults": 2,
            "children": 0,
            "country": "India",
            "customer_type": "Transient",
            "meal_plan": "BB",
            "deposit_type": "No Deposit",
            "previous_cancellations": 0,
            "special_requests": 1,
            "daily_rate": 150.0,
            "reservation_status": "Checked-Out",
            "cancellation_date": "",
        },
        {
            "reservation_id": "RES-T02",
            "property_id": 2,
            "customer_id": "CUST-00002",
            "room_id": 2,
            "source_id": 2,
            "booking_date": "2024-04-01",
            "arrival_date": "2024-06-15",
            "lead_time_days": 75,
            "nights": 4,
            "adults": 2,
            "children": 1,
            "country": "United States",
            "customer_type": "Transient",
            "meal_plan": "HB",
            "deposit_type": "No Deposit",
            "previous_cancellations": 1,
            "special_requests": 0,
            "daily_rate": 220.0,
            "reservation_status": "Cancelled",
            "cancellation_date": "2024-05-20",
        },
    ])


def test_zero_night_stays():
    """Zero-night stays must be quarantined and logged, never dropped silently."""
    df = _make_sample_df()
    bad_row = df.iloc[[0]].copy()
    bad_row["reservation_id"] = "RES-ZERO"
    bad_row["nights"] = 0
    raw = pd.concat([df, bad_row], ignore_index=True)

    clean, dups, quar, log = clean_reservations(raw)
    assert len(clean) == 2
    assert len(dups) == 0
    assert len(quar) == 1
    assert quar.iloc[0]["quarantine_reason"] == "zero_night_stay"
    assert (clean["nights"] >= 1).all()
    assert int(log.loc[log["issue"] == "zero_night_stay", "rows_affected"].iloc[0]) == 1

    # Also verify full pipeline quarantine output
    real_quar = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "quarantined_reservations.csv")
    assert (real_quar["quarantine_reason"] == "zero_night_stay").sum() == 720


def test_missing_country():
    """Missing or blank country must be imputed as 'Unknown' with 0 rows dropped."""
    df = _make_sample_df()
    df.loc[0, "country"] = np.nan
    df.loc[1, "country"] = "   "

    clean, dups, quar, log = clean_reservations(df)
    assert len(clean) == 2
    assert len(quar) == 0
    assert (clean["country"] == "Unknown").all()
    assert int(log.loc[log["issue"] == "missing_country", "rows_affected"].iloc[0]) == 2

    # Also verify full clean fact table has zero nulls and exact imputed count
    real_fact = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "fact_reservations.csv")
    assert real_fact["country"].isna().sum() == 0
    assert (real_fact["country"] == "Unknown").sum() == 2400


def test_duplicate_bookings():
    """Duplicate reservation_ids must be deduplicated, logged, and accounted for."""
    df = _make_sample_df()
    raw = pd.concat([df, df.iloc[[0]].copy()], ignore_index=True)

    clean, dups, quar, log = clean_reservations(raw)
    assert len(raw) == len(clean) + len(dups) + len(quar)
    assert len(dups) == 1
    assert clean["reservation_id"].is_unique
    assert int(log.loc[log["issue"] == "duplicate_reservation_id", "rows_affected"].iloc[0]) == 1

    # Verify full clean dataset has zero duplicate reservation_ids
    real_fact = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "fact_reservations.csv")
    assert real_fact["reservation_id"].is_unique


def test_negative_lead_time_and_invalid_rate_quarantined():
    """Negative lead times and non-positive daily rates must be quarantined."""
    df = _make_sample_df()
    neg_lt = df.iloc[[0]].copy()
    neg_lt["reservation_id"] = "RES-NEGLT"
    neg_lt["booking_date"] = "2024-05-15"  # after arrival_date 2024-05-10

    bad_rate = df.iloc[[0]].copy()
    bad_rate["reservation_id"] = "RES-BADRATE"
    bad_rate["daily_rate"] = 0.0

    raw = pd.concat([df, neg_lt, bad_rate], ignore_index=True)
    clean, dups, quar, _ = clean_reservations(raw)
    assert len(clean) == 2
    assert set(quar["quarantine_reason"]) == {"negative_lead_time", "invalid_daily_rate"}


def test_row_accounting_and_no_orphan_keys():
    """Raw rows must equal clean + duplicates + quarantined, with zero orphan keys."""
    raw_df = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "reservations_raw.csv")
    fact = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "fact_reservations.csv")
    dups = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "duplicates_removed.csv")
    quar = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "quarantined_reservations.csv")

    assert len(raw_df) == len(fact) + len(dups) + len(quar)

    dim_prop = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "dim_property.csv")
    dim_cust = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "dim_customer.csv")
    dim_room = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "dim_room.csv")
    dim_source = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "dim_source.csv")
    dim_cal = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "dim_calendar.csv")

    assert set(fact["property_id"]).issubset(set(dim_prop["property_id"]))
    assert set(fact["customer_id"]).issubset(set(dim_cust["customer_id"]))
    assert set(fact["room_id"]).issubset(set(dim_room["room_id"]))
    assert set(fact["source_id"]).issubset(set(dim_source["source_id"]))
    assert set(fact["booking_date"]).issubset(set(dim_cal["date_key"]))
    assert set(fact["arrival_date"]).issubset(set(dim_cal["date_key"]))


def test_adr_excludes_cancelled_and_noshow():
    """ADR and Realised Revenue must strictly include Checked-Out rows only."""
    df = pd.DataFrame([
        {"reservation_id": "R1", "reservation_status": "Checked-Out", "daily_rate": 100.0, "nights": 2, "lead_time_days": 5},
        {"reservation_id": "R2", "reservation_status": "Checked-Out", "daily_rate": 200.0, "nights": 2, "lead_time_days": 10},
        {"reservation_id": "R3", "reservation_status": "Cancelled", "daily_rate": 9999.0, "nights": 5, "lead_time_days": 60},
        {"reservation_id": "R4", "reservation_status": "No-Show", "daily_rate": 8888.0, "nights": 3, "lead_time_days": 2},
    ])
    kpis = compute_kpis(df)
    # Checked-Out revenue = 100*2 + 200*2 = 600 over 4 nights => ADR = 150.00
    assert kpis["adr_checked_out"] == 150.0
    assert kpis["realised_revenue"] == 600.0
    assert kpis["cancellation_rate"] == 0.25


def test_lead_time_features_and_bands():
    """Verify engineered Python lead-time and stay-length features."""
    fact = pd.read_csv(PROJECT_ROOT / "data" / "clean" / "fact_reservations.csv")
    expected_cols = {
        "lead_time_days",
        "lead_time_band",
        "booking_month",
        "arrival_month",
        "is_weekend_arrival",
        "stay_length_band",
    }
    assert expected_cols.issubset(set(fact.columns))
    assert set(fact["lead_time_band"].unique()) == {
        "0-3 days",
        "4-14 days",
        "15-45 days",
        "46-120 days",
        "121+ days",
    }
    assert (fact["lead_time_days"] >= 0).all()


def test_python_sql_reconciliation_zero_diff():
    """Python and SQLite SQL cancellation rates must match across all 46 slices."""
    recon = pd.read_csv(PROJECT_ROOT / "reports" / "reconciliation.csv")
    assert list(recon.columns) == ["slice", "python", "sql", "difference"]
    assert len(recon) == 46
    assert recon["difference"].max() <= 1e-6
