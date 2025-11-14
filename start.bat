@echo off
REM SponsorScope.ai Startup Script for Windows
REM This script starts all services for the application

setlocal enabledelayedexpansion

echo 🚀 Starting SponsorScope.ai...

REM Check if we're in the right directory
if not exist "package.json" (
    echo ❌ Please run this script from the project root directory
    exit /b 1
)

if not exist "backend" (
    echo ❌ Backend directory not found
    exit /b 1
)

REM Check for required tools
echo 🔍 Checking prerequisites...

where node >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Node.js is not installed
    exit /b 1
)

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Python is not installed
    exit /b 1
)

where redis-server >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Redis is not installed
    echo ⚠️  Please install Redis: https://redis.io/download
    exit /b 1
)

echo ✅ All prerequisites found

REM Start Redis
echo 🔄 Starting Redis...
start /min redis-server

REM Setup backend Python environment
echo 🐍 Setting up Python backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 📦 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

REM Check if .env file exists
if not exist ".env" (
    echo ⚠️  No .env file found. Copying from .env.example
    copy .env.example .env
    echo ❌ Please edit backend\.env with your API keys before continuing
    echo ⚠️  Required: OPENAI_API_KEY
    echo ⚠️  Optional: APIFY_API_KEY
    cd ..
    pause
    exit /b 1
)

REM Start backend server
echo 🚀 Starting FastAPI server...
start /min python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

REM Start Celery worker
echo 🚀 Starting Celery worker...
start /min celery -A backend.celery_app worker --loglevel=info --concurrency=2

REM Start Celery beat (optional)
echo 🚀 Starting Celery beat...
start /min celery -A backend.celery_app beat --loglevel=info

cd ..

REM Install frontend dependencies
echo 📦 Installing frontend dependencies...
call npm install

REM Start frontend
echo 🚀 Starting frontend...
start /min npm run dev

REM Wait a bit for services to start
echo ⏳ Waiting for services to start...
timeout /t 10 /nobreak >nul

REM Check if services are running
echo 📊 Checking service status...
curl -s "http://localhost:8000/health" >nul 2>nul
if %errorlevel% equ 0 (
    echo ✅ Backend API is ready
) else (
    echo ❌ Backend API might still be starting
)

curl -s "http://localhost:5173" >nul 2>nul
if %errorlevel% equ 0 (
    echo ✅ Frontend is ready
) else (
    echo ⚠️  Frontend might still be starting
)

echo.
echo 🎉 SponsorScope.ai is starting up!
echo.
echo 📊 Services Status:
echo   • Frontend: http://localhost:5173
echo   • Backend API: http://localhost:8000
echo   • API Docs: http://localhost:8000/docs
echo   • Redis: localhost:6379
echo.
echo ⚠️  Make sure to configure your API keys in backend\.env
echo.
echo To stop all services, close all the command windows that opened.
echo.
echo ✅ Startup complete!

REM Create stop script
echo @echo off > stop.bat
echo echo 🛑 Stopping SponsorScope.ai... >> stop.bat
echo taskkill /F /IM python.exe 2>nul >> stop.bat
echo taskkill /F /IM node.exe 2>nul >> stop.bat
echo taskkill /F /IM redis-server.exe 2>nul >> stop.bat
echo taskkill /F /IM celery.exe 2>nul >> stop.bat
echo echo ✅ All services stopped >> stop.bat
echo pause >> stop.bat

echo.
echo Created stop.bat to stop all services

pause