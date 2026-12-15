@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo  Launching Hotel Booking & Cancellation Streamlit Dashboard
echo  (Synthetic Data, Seed 2027)
echo ============================================================
echo.

if not exist "data\clean\fact_reservations.csv" (
    echo Clean data not found. Generating and cleaning data first...
    python src\generate_data.py
    if errorlevel 1 goto :error
    python src\clean_data.py
    if errorlevel 1 goto :error
)

echo Starting Streamlit at http://localhost:8501 ...
echo Press Ctrl+C in this window to stop the dashboard.
echo.
python -m streamlit run app\streamlit_app.py
if errorlevel 1 goto :error
goto :end

:error
echo.
echo [ERROR] Could not start Streamlit dashboard (exit code %errorlevel%).
pause
exit /b 1

:end
endlocal
