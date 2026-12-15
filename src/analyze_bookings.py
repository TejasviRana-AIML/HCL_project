"""
Analytical KPI Computation & 5-Chart Visualization Suite (Project 20).

Computes all project KPIs strictly following the verified formulas:
- Cancellation Rate = Cancelled / Total Clean Reservations
- ADR = SUM(daily_rate * nights) / SUM(nights) for Checked-Out reservations ONLY
- Realised Revenue = SUM(daily_rate * nights) for Checked-Out reservations ONLY
- Revenue Lost to Cancellations = SUM(daily_rate * nights) for Cancelled reservations

Generates 5 PNG charts in reports/ and prints verified summary numbers.
NOTE: All data analyzed is synthetic (seed 2027).
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


LEAD_BAND_ORDER = ["0-3 days", "4-14 days", "15-45 days", "46-120 days", "121+ days"]


def compute_kpis(df: pd.DataFrame) -> dict[str, float | int]:
    """Compute core portfolio KPIs on a clean reservation DataFrame."""
    total = int(len(df))
    cancelled_mask = df["reservation_status"] == "Cancelled"
    checked_mask = df["reservation_status"] == "Checked-Out"
    noshow_mask = df["reservation_status"] == "No-Show"

    cancelled_cnt = int(cancelled_mask.sum())
    checked_cnt = int(checked_mask.sum())
    noshow_cnt = int(noshow_mask.sum())

    cancel_rate = cancelled_cnt / total if total > 0 else 0.0
    noshow_rate = noshow_cnt / total if total > 0 else 0.0
    avg_lead = float(df["lead_time_days"].mean()) if total > 0 else 0.0
    avg_los = float(df["nights"].mean()) if total > 0 else 0.0

    # Strict rule: ADR and Realised Revenue use Checked-Out rows ONLY
    checked_df = df.loc[checked_mask]
    checked_rev = float((checked_df["daily_rate"] * checked_df["nights"]).sum())
    checked_nights = int(checked_df["nights"].sum())
    adr = checked_rev / checked_nights if checked_nights > 0 else 0.0

    cancelled_df = df.loc[cancelled_mask]
    lost_rev = float((cancelled_df["daily_rate"] * cancelled_df["nights"]).sum())

    return {
        "total_clean_reservations": total,
        "checked_out_reservations": checked_cnt,
        "cancelled_reservations": cancelled_cnt,
        "no_show_reservations": noshow_cnt,
        "cancellation_rate": round(cancel_rate, 6),
        "no_show_rate": round(noshow_rate, 6),
        "avg_lead_time_days": round(avg_lead, 2),
        "avg_length_of_stay": round(avg_los, 2),
        "adr_checked_out": round(adr, 2),
        "realised_revenue": round(checked_rev, 2),
        "lost_revenue_cancelled": round(lost_rev, 2),
    }


def run_analysis(project_root: Path) -> dict[str, float | int]:
    """Load clean Star-Schema tables, compute KPIs, and save 5 charts in reports/."""
    clean_dir = project_root / "data" / "clean"
    reports_dir = project_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    fact = pd.read_csv(clean_dir / "fact_reservations.csv")
    dim_prop = pd.read_csv(clean_dir / "dim_property.csv")
    dim_source = pd.read_csv(clean_dir / "dim_source.csv")
    dim_cust = pd.read_csv(clean_dir / "dim_customer.csv")

    df = (
        fact.merge(dim_prop[["property_id", "property_name"]], on="property_id", how="left")
        .merge(dim_source[["source_id", "source_name", "channel_group", "commission_pct"]], on="source_id", how="left")
        .merge(dim_cust[["customer_id", "is_repeat_guest"]], on="customer_id", how="left")
    )
    df["is_cancelled"] = (df["reservation_status"] == "Cancelled").astype(int)
    df["booking_value"] = df["daily_rate"] * df["nights"]

    kpis = compute_kpis(df)
    pd.DataFrame([kpis]).to_csv(reports_dir / "kpi_summary.csv", index=False)

    plt.rcParams.update({"axes.edgecolor": "#CCCCCC", "axes.linewidth": 0.8})

    # --- Chart 1: Monthly Cancellation Rate & Volume Trend (36 months) ---
    monthly = (
        df.groupby("arrival_month", as_index=False)
        .agg(
            total_res=("reservation_id", "count"),
            cancel_rate=("is_cancelled", "mean"),
        )
        .sort_values("arrival_month")
    )
    fig, ax1 = plt.subplots(figsize=(12, 5))
    ax1.bar(monthly["arrival_month"], monthly["total_res"], color="#B8D4E8", label="Clean Reservations")
    ax1.set_ylabel("Reservations", color="#2B5B84", fontweight="bold")
    ax1.tick_params(axis="x", rotation=60, labelsize=8)

    ax2 = ax1.twinx()
    ax2.plot(monthly["arrival_month"], monthly["cancel_rate"] * 100, color="#C0392B", marker="o", linewidth=2, markersize=4, label="Cancellation Rate (%)")
    ax2.axhline(kpis["cancellation_rate"] * 100, color="#7F8C8D", linestyle="--", linewidth=1.2, label=f"Overall Avg ({kpis['cancellation_rate']*100:.2f}%)")
    ax2.set_ylabel("Cancellation Rate (%)", color="#C0392B", fontweight="bold")
    ax2.set_ylim(0, 40)

    plt.title("Monthly Reservation Volume vs Cancellation Rate (Synthetic Data, Jan 2023 - Dec 2025)", fontsize=12, fontweight="bold")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True)
    plt.tight_layout()
    plt.savefig(reports_dir / "01_monthly_cancellation_trend.png", dpi=150)
    plt.close(fig)

    # --- Chart 2: Booking Channel Cancellation Rate & Realised Revenue ---
    ch = (
        df.groupby("source_name", as_index=False)
        .agg(
            cancel_rate=("is_cancelled", "mean"),
            realised_rev=("booking_value", lambda s: s[df.loc[s.index, "reservation_status"] == "Checked-Out"].sum()),
        )
        .sort_values("cancel_rate", ascending=True)
    )
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(12, 4.8))
    bars1 = ax_l.barh(ch["source_name"], ch["cancel_rate"] * 100, color="#E67E22")
    ax_l.set_title("Cancellation Rate by Booking Channel (%)", fontweight="bold")
    ax_l.set_xlabel("Cancellation Rate (%)")
    for b in bars1:
        ax_l.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}%", va="center", fontsize=9)
    ax_l.set_xlim(0, ch["cancel_rate"].max() * 118)

    bars2 = ax_r.barh(ch["source_name"], ch["realised_rev"] / 1e6, color="#2E86AB")
    ax_r.set_title("Realised Revenue by Channel (Checked-Out Only, $M)", fontweight="bold")
    ax_r.set_xlabel("Realised Revenue ($ Millions)")
    for b in bars2:
        ax_r.text(b.get_width() + 0.12, b.get_y() + b.get_height() / 2, f"${b.get_width():.2f}M", va="center", fontsize=9)
    ax_r.set_xlim(0, (ch["realised_rev"].max() / 1e6) * 1.22)

    plt.suptitle("Channel Performance: Risk vs Realised Revenue (Synthetic Data)", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(reports_dir / "02_channel_cancel_and_revenue.png", dpi=150)
    plt.close(fig)

    # --- Chart 3: Lead-Time Band Cancellation Curve & Lost Revenue ---
    lt = (
        df.groupby("lead_time_band", as_index=False)
        .agg(
            total_res=("reservation_id", "count"),
            cancel_rate=("is_cancelled", "mean"),
            lost_rev=("booking_value", lambda s: s[df.loc[s.index, "reservation_status"] == "Cancelled"].sum()),
        )
    )
    lt["lead_time_band"] = pd.Categorical(lt["lead_time_band"], categories=LEAD_BAND_ORDER, ordered=True)
    lt = lt.sort_values("lead_time_band")

    fig, ax1 = plt.subplots(figsize=(9.5, 4.8))
    bars = ax1.bar(lt["lead_time_band"].astype(str), lt["lost_rev"] / 1e6, color="#D98880", label="Lost Revenue ($M)")
    ax1.set_ylabel("Lost Revenue to Cancellations ($ Millions)", color="#922B21", fontweight="bold")
    for b in bars:
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.06, f"${b.get_height():.2f}M", ha="center", fontsize=9)

    ax2 = ax1.twinx()
    ax2.plot(lt["lead_time_band"].astype(str), lt["cancel_rate"] * 100, color="#1F618D", marker="s", linewidth=2.5, label="Cancellation Rate (%)")
    ax2.set_ylabel("Cancellation Rate (%)", color="#1F618D", fontweight="bold")
    ax2.set_ylim(0, 60)
    for x_i, y_val in enumerate(lt["cancel_rate"] * 100):
        ax2.text(x_i, y_val + 1.8, f"{y_val:.1f}%", ha="center", color="#1F618D", fontweight="bold", fontsize=9)

    plt.title("Cancellation Rate & Lost Revenue Across Lead-Time Bands (Synthetic Data)", fontsize=12, fontweight="bold")
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="upper left")
    plt.tight_layout()
    plt.savefig(reports_dir / "03_lead_time_cancellation_curve.png", dpi=150)
    plt.close(fig)

    # --- Chart 4: Property x Deposit Type Cancellation Heatmap ---
    piv = (
        df.pivot_table(
            index="property_name",
            columns="deposit_type",
            values="is_cancelled",
            aggfunc="mean",
        )
        * 100.0
    )
    piv = piv[["No Deposit", "Refundable", "Non Refund"]]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    im = ax.imshow(piv.values, cmap="YlOrRd", aspect="auto", vmin=0, vmax=35)
    ax.set_xticks(range(len(piv.columns)))
    ax.set_xticklabels(piv.columns, fontweight="bold")
    ax.set_yticks(range(len(piv.index)))
    ax.set_yticklabels(piv.index, fontweight="bold")
    for i in range(len(piv.index)):
        for j in range(len(piv.columns)):
            val = piv.values[i, j]
            ax.text(j, i, f"{val:.1f}%", ha="center", va="center", color="black" if val < 22 else "white", fontweight="bold")
    fig.colorbar(im, ax=ax, label="Cancellation Rate (%)")
    plt.title("Cancellation Rate (%) by Property and Deposit Policy (Synthetic Data)", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(reports_dir / "04_deposit_property_heatmap.png", dpi=150)
    plt.close(fig)

    # --- Chart 5: Top High-Risk Booking Profiles vs Overall Baseline ---
    df["prior_cancel_status"] = np.where(df["previous_cancellations"] > 0, "Prior Cancel >= 1", "Prior Cancel = 0")
    prof = (
        df.groupby(["lead_time_band", "source_name", "deposit_type", "customer_type", "prior_cancel_status"], as_index=False)
        .agg(
            reservation_count=("reservation_id", "count"),
            cancelled_count=("is_cancelled", "sum"),
            cancel_rate=("is_cancelled", "mean"),
            lost_rev=("booking_value", lambda s: s[df.loc[s.index, "reservation_status"] == "Cancelled"].sum()),
        )
    )
    prof = prof[prof["reservation_count"] >= 50].sort_values(["cancel_rate", "reservation_count"], ascending=[False, False]).head(8).copy()
    prof["profile_label"] = (
        prof["lead_time_band"] + " | " + prof["source_name"].str.replace("Online Travel Agent", "OTA")
        + " | " + prof["deposit_type"] + " | " + prof["customer_type"] + " | " + prof["prior_cancel_status"]
    )
    prof.to_csv(reports_dir / "high_risk_profiles.csv", index=False)

    prof_plot = prof.sort_values("cancel_rate", ascending=True)
    fig, ax = plt.subplots(figsize=(11, 5.2))
    bars = ax.barh(prof_plot["profile_label"], prof_plot["cancel_rate"] * 100, color="#B03A2E")
    ax.axvline(kpis["cancellation_rate"] * 100, color="#2C3E50", linestyle="--", linewidth=1.6, label=f"Overall Baseline ({kpis['cancellation_rate']*100:.2f}%)")
    for b, cnt in zip(bars, prof_plot["reservation_count"]):
        ax.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}% (n={cnt})", va="center", fontsize=8.5)
    ax.set_xlim(0, 102)
    ax.set_xlabel("Cancellation Rate (%)")
    ax.set_title("Top High-Risk Booking Profiles (n >= 50) vs Overall Baseline (Synthetic Data)", fontsize=12, fontweight="bold")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(reports_dir / "05_high_risk_segments.png", dpi=150)
    plt.close(fig)

    print("KPI Summary (Synthetic Data):")
    for k, v in kpis.items():
        print(f"  {k}: {v}")
    print("Generated 5 charts in reports/.")
    return kpis


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    run_analysis(root)
