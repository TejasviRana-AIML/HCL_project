"""
SQLite Star-Schema Loader, Query Runner, and Python-vs-SQL Reconciler (Project 20).

1. Creates data/hotel_bookings.db from sql/schema.sql and loads the 6 clean CSV tables.
2. Enforces PRAGMA foreign_keys = ON and verifies zero foreign-key violations.
3. Executes all 7 SQL queries from sql/queries_sqlite.sql and saves each as CSV in reports/.
4. Reconciles cancellation rates by arrival_month, channel (source_name), and lead_time_band
   between Python (pandas) and SQLite SQL, saving reports/reconciliation.csv with columns:
       slice, python, sql, difference
"""

from __future__ import annotations

from pathlib import Path
import re
import sqlite3
import pandas as pd


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split sql/queries_sqlite.sql by '-- QUERY_NAME: <name>' markers."""
    pattern = re.compile(r"--\s*QUERY_NAME:\s*([A-Za-z0-9_]+)")
    matches = list(pattern.finditer(sql_text))
    queries: list[tuple[str, str]] = []
    for idx, m in enumerate(matches):
        name = m.group(1)
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(sql_text)
        stmt = sql_text[start:end].strip().rstrip(";")
        if stmt:
            queries.append((name, stmt))
    return queries


def build_sqlite_database(project_root: Path) -> Path:
    """Create and populate SQLite database from clean Star-Schema CSV files."""
    clean_dir = project_root / "data" / "clean"
    db_path = project_root / "data" / "hotel_bookings.db"
    schema_path = project_root / "sql" / "schema.sql"

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema_path.read_text(encoding="utf-8"))

        # Load dimensions first, then fact table
        table_files = [
            ("dim_property", "dim_property.csv"),
            ("dim_customer", "dim_customer.csv"),
            ("dim_room", "dim_room.csv"),
            ("dim_source", "dim_source.csv"),
            ("dim_calendar", "dim_calendar.csv"),
            ("fact_reservations", "fact_reservations.csv"),
        ]
        for table_name, filename in table_files:
            df = pd.read_csv(clean_dir / filename, keep_default_na=False)
            if table_name == "fact_reservations":
                # Store blank cancellation_date as SQL NULL
                df["cancellation_date"] = df["cancellation_date"].replace("", None)
            df.to_sql(table_name, conn, if_exists="append", index=False)

        fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
        assert len(fk_violations) == 0, f"SQLite foreign key violations found: {fk_violations[:5]}"
        conn.commit()
    finally:
        conn.close()

    return db_path


def run_queries_and_reconcile(project_root: Path, db_path: Path) -> pd.DataFrame:
    """Run all 7 SQLite queries and produce reports/reconciliation.csv."""
    reports_dir = project_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    clean_dir = project_root / "data" / "clean"

    sql_text = (project_root / "sql" / "queries_sqlite.sql").read_text(encoding="utf-8")
    named_queries = parse_named_queries(sql_text)

    conn = sqlite3.connect(db_path)
    results_map: dict[str, pd.DataFrame] = {}
    try:
        for q_name, stmt in named_queries:
            q_df = pd.read_sql_query(stmt, conn)
            out_csv = reports_dir / f"{q_name}.csv"
            q_df.to_csv(out_csv, index=False)
            results_map[q_name] = q_df
            print(f"Saved SQL query result: {out_csv.name} ({len(q_df)} rows)")
    finally:
        conn.close()

    # Load clean data in Python for independent cancellation-rate calculation
    fact = pd.read_csv(clean_dir / "fact_reservations.csv")
    dim_source = pd.read_csv(clean_dir / "dim_source.csv")
    fact = fact.merge(dim_source[["source_id", "source_name"]], on="source_id", how="left")
    fact["is_cancelled"] = (fact["reservation_status"] == "Cancelled").astype(int)

    reconciliation_rows: list[dict[str, object]] = []

    # 1. Month slices (Python vs Q1)
    py_month = fact.groupby("arrival_month")["is_cancelled"].mean().round(6)
    sql_month = results_map["sql_q1_monthly_cancellation_kpis"].set_index("arrival_month")["cancellation_rate"]
    for month_key in sorted(py_month.index):
        py_val = float(py_month.loc[month_key])
        sql_val = float(sql_month.loc[month_key])
        reconciliation_rows.append({
            "slice": f"month:{month_key}",
            "python": round(py_val, 6),
            "sql": round(sql_val, 6),
            "difference": round(abs(py_val - sql_val), 8),
        })

    # 2. Channel slices (Python vs Q2)
    py_channel = fact.groupby("source_name")["is_cancelled"].mean().round(6)
    sql_channel = results_map["sql_q2_channel_performance"].set_index("source_name")["cancellation_rate"]
    for ch_key in sorted(py_channel.index):
        py_val = float(py_channel.loc[ch_key])
        sql_val = float(sql_channel.loc[ch_key])
        reconciliation_rows.append({
            "slice": f"channel:{ch_key}",
            "python": round(py_val, 6),
            "sql": round(sql_val, 6),
            "difference": round(abs(py_val - sql_val), 8),
        })

    # 3. Lead-time band slices (Python vs Q3)
    py_lt = fact.groupby("lead_time_band")["is_cancelled"].mean().round(6)
    sql_lt = results_map["sql_q3_lead_time_band_analysis"].set_index("lead_time_band")["cancellation_rate"]
    for band_key in ["0-3 days", "4-14 days", "15-45 days", "46-120 days", "121+ days"]:
        py_val = float(py_lt.loc[band_key])
        sql_val = float(sql_lt.loc[band_key])
        reconciliation_rows.append({
            "slice": f"lead_time_band:{band_key}",
            "python": round(py_val, 6),
            "sql": round(sql_val, 6),
            "difference": round(abs(py_val - sql_val), 8),
        })

    recon_df = pd.DataFrame(reconciliation_rows, columns=["slice", "python", "sql", "difference"])
    recon_path = reports_dir / "reconciliation.csv"
    recon_df.to_csv(recon_path, index=False)

    max_diff = recon_df["difference"].max()
    print(f"Reconciliation slices: {len(recon_df)}, max abs difference: {max_diff:.8f}")
    assert max_diff <= 1e-6, f"Reconciliation mismatch detected! Max diff = {max_diff}"
    return recon_df


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    database_path = build_sqlite_database(root)
    run_queries_and_reconcile(root, database_path)
