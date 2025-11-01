@echo off
REM DeepSecure Quick Start Script for Windows

echo 🚀 Starting DeepSecure Platform...
echo.

REM Check if Docker is available
docker --version >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Docker detected
    echo Building and starting containers...
    docker-compose up --build
) else (
    echo ⚠️  Docker not found. Starting in local mode...
    echo.
    
    REM Check if virtual environment exists
    if not exist "venv" (
        echo Creating virtual environment...
        python -m venv venv
    )
    
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
    
    echo Installing dependencies...
    pip install -r requirements.txt
    
    echo Starting Flask application...
    python run.py
)

pause

