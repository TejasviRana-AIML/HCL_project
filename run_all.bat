@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo  Project 20: Hotel Booking and Cancellation Analysis
echo  Running Full Local Pipeline (Synthetic Data, Seed 2027)
echo ============================================================
echo.

echo [1/5] Generating synthetic raw reservations...
python src\generate_data.py
if errorlevel 1 goto :error
echo.

echo [2/5] Cleaning data, quarantining invalid rows, and building Star Schema...
python src\clean_data.py
if errorlevel 1 goto :error
echo.

echo [3/5] Building SQLite database, running 7 SQL queries, and reconciling...
python sql\run_sqlite_pipeline.py
if errorlevel 1 goto :error
echo.

echo [4/5] Computing KPIs and generating 5 charts in reports\...
python src\analyze_bookings.py
if errorlevel 1 goto :error
echo.

echo [5/5] Running automated pytest suite...
python -m pytest -v
if errorlevel 1 goto :error
echo.

echo ============================================================
echo  Pipeline completed successfully!
echo  To launch the Streamlit app, run:
echo      streamlit run app\streamlit_app.py
echo  Or run: run_all.bat --streamlit
echo ============================================================

if /I "%~1"=="--streamlit" (
    python -m streamlit run app\streamlit_app.py
    goto :end
)

if /I "%~1"=="--ci" goto :end
pause
goto :end

:error
echo.
echo [ERROR] Pipeline failed with exit code %errorlevel%.
if /I not "%~1"=="--ci" pause
exit /b 1

:end
endlocal
