# Local Development Scripts
# Windows PowerShell Scripts for local development

# ===================
# Start Everything
# ===================

Write-Host "Starting Instagram AI SaaS - Local Development" -ForegroundColor Green
Write-Host "=================================================" -ForegroundColor Green

# Start PostgreSQL (if installed locally)
Write-Host "`nStarting PostgreSQL..." -ForegroundColor Yellow
# Uncomment if using local PostgreSQL:
# Start-Process -FilePath "pg_ctl" -ArgumentList "start -D C:\Program Files\PostgreSQL\15\data" -NoNewWindow

# Start Redis (if installed locally)
Write-Host "Starting Redis..." -ForegroundColor Yellow
# Uncomment if using local Redis:
# Start-Process -FilePath "redis-server" -NoNewWindow

Write-Host "`nMake sure you have:" -ForegroundColor Cyan
Write-Host "  - PostgreSQL running on port 5432" -ForegroundColor Cyan
Write-Host "  - Redis running on port 6379" -ForegroundColor Cyan
Write-Host "  - ngrok tunnel to port 8000" -ForegroundColor Cyan
Write-Host "`nThen run:" -ForegroundColor Green
Write-Host "  uvicorn backend.main:app --reload" -ForegroundColor White
Write-Host "  rq worker default automation ai" -ForegroundColor White