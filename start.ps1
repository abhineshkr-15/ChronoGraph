# ChronoGraph startup script
$python = "C:\Users\ABHINESH\AppData\Local\Programs\Python\Python310\python.exe"
$root   = $PSScriptRoot

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  ChronoGraph - Temporal GraphRAG" -ForegroundColor Cyan
Write-Host "============================================`n" -ForegroundColor Cyan

# .env
if (-not (Test-Path "$root\backend\.env")) {
    Copy-Item "$root\backend\.env.example" "$root\backend\.env"
    Write-Host "  Created .env from .env.example" -ForegroundColor Yellow
}

# Backend
Write-Host "[1/2] Starting FastAPI backend..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command",
    "Set-Location '$root\backend'; & '$python' -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
Start-Sleep -Seconds 2

# Frontend
Write-Host "[2/2] Starting Next.js frontend..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command",
    "Set-Location '$root\frontend'; npm run dev"

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  Frontend:  http://localhost:3000" -ForegroundColor White
Write-Host "  Backend:   http://localhost:8000" -ForegroundColor White
Write-Host "  API Docs:  http://localhost:8000/docs" -ForegroundColor White
Write-Host "============================================" -ForegroundColor Cyan
