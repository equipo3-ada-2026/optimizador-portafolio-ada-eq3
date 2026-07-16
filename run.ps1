# Arranque local (Windows) — backend FastAPI + frontend Vite en ventanas separadas.
# Uso:  powershell -ExecutionPolicy Bypass -File run.ps1
$ErrorActionPreference = "Stop"
$raiz = $PSScriptRoot

# Backend (usa el venv si existe)
$py = Join-Path $raiz ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { $py = "python" }
Start-Process powershell -ArgumentList "-NoExit", "-Command",
  "cd '$raiz'; & '$py' -m uvicorn backend.main:app --reload --port 8000"

# Frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command",
  "cd '$raiz\frontend'; npm run dev"

Write-Host "Backend:  http://localhost:8000/docs"
Write-Host "Frontend: http://localhost:5173"
