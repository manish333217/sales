@echo off
setlocal
cd /d "%~dp0"

echo ===============================================
echo   Sales Analytics Dashboard - Setup and Run
echo ===============================================

if not exist ".env" (
    echo.
    echo ERROR: Your .env file was not found.
    echo Copy the existing .env file from your previous project folder
    echo into this folder, then run this file again.
    echo Do not share your database password.
    pause
    exit /b 1
)

if not exist "venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    python -m venv venv
    if errorlevel 1 goto :error
)

call "venv\Scripts\activate.bat"
echo Installing project requirements...
python -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo Starting Sales Analytics Dashboard...
echo Open http://127.0.0.1:8000/ in your browser.
echo Press CTRL+C to stop the server.
python -m uvicorn app.main:app --reload
if errorlevel 1 goto :error
exit /b 0

:error
echo.
echo Setup or startup failed. Read the error shown above.
pause
exit /b 1
