@echo off
title TripStar

echo ============================================
echo   TripStar - Starting...
echo ============================================
echo.

cd /d "%~dp0"

echo [1/2] Starting Backend (FastAPI on :8000)...
start "TripStar-Backend" cmd /k "cd /d backend && .venv\Scripts\activate && uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload"

echo [2/2] Starting Frontend (Vite on :5173)...
start "TripStar-Frontend" cmd /k "cd /d frontend && npm run dev"

echo.
echo ============================================
echo   Backend:  http://localhost:8000/docs
echo   Frontend: http://localhost:5173
echo ============================================
echo.
echo Close the Backend/Frontend windows to stop services.

pause
