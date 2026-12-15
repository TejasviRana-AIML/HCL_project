"""Pytest hook to record PASS/FAIL for each test into reports/test_results.csv."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import pytest


_RESULTS: list[dict[str, str]] = []


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        _RESULTS.append({
            "test_case": item.name,
            "status": "PASS" if rep.passed else "FAIL",
            "duration_sec": f"{rep.duration:.4f}",
            "details": "" if rep.passed else str(rep.longrepr).splitlines()[-1],
        })


def pytest_sessionfinish(session, exitstatus):
    if _RESULTS:
        reports_dir = Path(__file__).resolve().parents[1] / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        out_path = reports_dir / "test_results.csv"
        pd.DataFrame(_RESULTS).to_csv(out_path, index=False)
