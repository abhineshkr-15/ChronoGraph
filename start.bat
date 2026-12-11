@echo off
echo ============================================
echo   ChronoGraph - Temporal GraphRAG
echo ============================================
echo.

set PYTHON=C:\Users\ABHINESH\AppData\Local\Programs\Python\Python310\python.exe

echo [1/3] Starting Python API server on http://localhost:8000 ...
if not exist "%~dp0backend\.env" (
    copy "%~dp0backend\.env.example" "%~dp0backend\.env" >nul
    echo   Created .env from .env.example
)
start cmd /k "cd /d %~dp0backend && %PYTHON% -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3 /nobreak >nul

echo [2/3] Starting Next.js frontend on http://localhost:3000 ...
start cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ============================================
echo   ChronoGraph is running!
echo.
echo   Frontend:  http://localhost:3000
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo ============================================
echo.
pause
