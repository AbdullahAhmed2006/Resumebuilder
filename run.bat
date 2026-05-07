@echo off
setlocal enabledelayedexpansion

echo.
echo ============================================
echo   CV Builder - Setup and Run
echo ============================================
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Install from https://python.org
    pause & exit /b 1
)

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies.
    pause & exit /b 1
)

echo.
echo ============================================
echo   Starting CV Builder Server...
echo   Open: http://localhost:5000
echo   Press Ctrl+C to stop
echo ============================================
echo.

python app.py
pause
