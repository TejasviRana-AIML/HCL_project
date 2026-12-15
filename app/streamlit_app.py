"""
Interactive Streamlit Dashboard for Hotel Booking and Cancellation Analysis (Project 20).

Run locally with:
    streamlit run app/streamlit_app.py

NOTE: All reservation data displayed is 100% synthetic (seed 2027).
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Hotel Booking & Cancellation Analysis",
    page_icon="🏨",
    layout="wide",
)

LEAD_BAND_ORDER = ["0-3 days", "4-14 days", "15-45 days", "46-120 days", "121+ days"]
PROJECT_ROOT = Path(__file__).resolve().parents[1]


@st.cache_data
def load_clean_data() -> pd.DataFrame:
    """Load clean Star-Schema tables and merge dimension labels."""
    clean_dir = PROJECT_ROOT / "data" / "clean"
    fact = pd.read_csv(clean_dir / "fact_reservations.csv")
    dim_prop = pd.read_csv(clean_dir / "dim_property.csv")
    dim_source = pd.read_csv(clean_dir / "dim_source.csv")

    df = fact.merge(dim_prop[["property_id", "property_name"]], on="property_id", how="left").merge(
        dim_source[["source_id", "source_name", "channel_group", "commission_pct"]],
        on="source_id",
        how="left",
    )
    df["is_cancelled"] = (df["reservation_status"] == "Cancelled").astype(int)
    df["booking_value"] = df["daily_rate"] * df["nights"]
    return df


def main() -> None:
    df = load_clean_data()

    st.title("Hotel Booking and Cancellation Analysis")
    st.caption(
        "Synthetic Data Notice: All records are 100% synthetic (seed 2027, Jan 2023 – Dec 2025 across "
        "City Hotel, Resort Hotel, and Airport Hotel), modeled on the Hotel Booking Demand schema for educational use."
    )

    # --- Sidebar Filters (Month, Source, Lead-Time Band) ---
    st.sidebar.header("Filter Reservations")
    all_months = sorted(df["arrival_month"].unique().tolist())
    selected_months = st.sidebar.multiselect(
        "Arrival Month",
        options=all_months,
        default=all_months,
    )

    all_sources = sorted(df["source_name"].unique().tolist())
    selected_sources = st.sidebar.multiselect(
        "Booking Channel (Source)",
        options=all_sources,
        default=all_sources,
    )

    selected_bands = st.sidebar.multiselect(
        "Lead-Time Band",
        options=LEAD_BAND_ORDER,
        default=LEAD_BAND_ORDER,
    )

    filtered = df[
        df["arrival_month"].isin(selected_months)
        & df["source_name"].isin(selected_sources)
        & df["lead_time_band"].isin(selected_bands)
    ].copy()

    if filtered.empty:
        st.warning("No reservations match the selected filters. Adjust sidebar selections.")
        return

    # --- 4 KPI Tiles ---
    total_res = len(filtered)
    cancelled_cnt = int(filtered["is_cancelled"].sum())
    cancel_rate = (cancelled_cnt / total_res) * 100.0

    checked = filtered[filtered["reservation_status"] == "Checked-Out"]
    checked_rev = float(checked["booking_value"].sum())
    checked_nights = int(checked["nights"].sum())
    adr_checked_out = (checked_rev / checked_nights) if checked_nights > 0 else 0.0
    lost_rev = float(filtered.loc[filtered["reservation_status"] == "Cancelled", "booking_value"].sum())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Clean Reservations", f"{total_res:,}", f"{len(checked):,} Checked-Out")
    k2.metric("Cancellation Rate", f"{cancel_rate:.2f}%", f"{cancelled_cnt:,} Cancelled")
    k3.metric("ADR (Checked-Out Only)", f"${adr_checked_out:,.2f}", f"{filtered['lead_time_days'].mean():.1f}d avg lead")
    k4.metric("Realised Revenue", f"${checked_rev:,.0f}", f"-${lost_rev:,.0f} lost to cancels", delta_color="off")

    st.divider()

    # --- 3 Charts ---
    c_left, c_right = st.columns(2)

    # Chart 1: Monthly Cancellation Rate Trend
    with c_left:
        st.subheader("1. Monthly Cancellation Rate Trend")
        monthly = (
            filtered.groupby("arrival_month", as_index=False)
            .agg(cancel_rate=("is_cancelled", "mean"), bookings=("reservation_id", "count"))
            .sort_values("arrival_month")
        )
        fig1, ax1 = plt.subplots(figsize=(6.5, 3.8))
        ax1.plot(monthly["arrival_month"], monthly["cancel_rate"] * 100, color="#C0392B", marker="o", linewidth=2)
        ax1.set_ylabel("Cancellation Rate (%)")
        ax1.tick_params(axis="x", rotation=60, labelsize=7.5)
        ax1.set_ylim(0, max(45, (monthly["cancel_rate"].max() * 100) + 5))
        ax1.grid(axis="y", alpha=0.3)
        fig1.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)

    # Chart 2: Cancellation Rate by Booking Channel
    with c_right:
        st.subheader("2. Cancellation Rate by Channel")
        ch = (
            filtered.groupby("source_name", as_index=False)
            .agg(cancel_rate=("is_cancelled", "mean"))
            .sort_values("cancel_rate", ascending=True)
        )
        fig2, ax2 = plt.subplots(figsize=(6.5, 3.8))
        bars = ax2.barh(ch["source_name"], ch["cancel_rate"] * 100, color="#2E86AB")
        for b in bars:
            ax2.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}%", va="center", fontsize=8.5)
        ax2.set_xlabel("Cancellation Rate (%)")
        ax2.set_xlim(0, max(45, ch["cancel_rate"].max() * 120))
        fig2.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

    # Chart 3: Cancellation Rate & Lost Revenue by Lead-Time Band
    st.subheader("3. Cancellation Rate & Lost Revenue by Lead-Time Band")
    lt = (
        filtered.groupby("lead_time_band", as_index=False)
        .agg(
            cancel_rate=("is_cancelled", "mean"),
            lost_rev=("booking_value", lambda s: s[filtered.loc[s.index, "reservation_status"] == "Cancelled"].sum()),
        )
    )
    lt["lead_time_band"] = pd.Categorical(lt["lead_time_band"], categories=LEAD_BAND_ORDER, ordered=True)
    lt = lt.sort_values("lead_time_band")

    fig3, ax3_l = plt.subplots(figsize=(10, 3.8))
    ax3_l.bar(lt["lead_time_band"].astype(str), lt["lost_rev"] / 1e6, color="#D98880", label="Lost Revenue ($M)")
    ax3_l.set_ylabel("Lost Revenue ($ Millions)", color="#922B21")
    ax3_r = ax3_l.twinx()
    ax3_r.plot(lt["lead_time_band"].astype(str), lt["cancel_rate"] * 100, color="#1F618D", marker="s", linewidth=2.2, label="Cancel Rate (%)")
    ax3_r.set_ylabel("Cancellation Rate (%)", color="#1F618D")
    ax3_r.set_ylim(0, 60)
    fig3.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)

    st.caption(
        "Project 20 (Hotel Booking & Cancellation Analysis) | Synthetic dataset (seed 2027). "
        "ADR & Realised Revenue strictly exclude Cancelled and No-Show reservations."
    )


if __name__ == "__main__":
    main()
