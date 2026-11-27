@echo off
REM FanPulse - End-to-End Pipeline Execution Script
REM Author: Lucky Sharma | Assignment: HCL Tech Data Analyst

echo ============================================================
echo   Running FanPulse Data Pipeline and Verification Tests
echo ============================================================

python run_pipeline.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Pipeline execution succeeded!
) else (
    echo.
    echo Pipeline execution encountered an error.
)
