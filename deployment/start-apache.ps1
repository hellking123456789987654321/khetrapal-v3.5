# ============================================================
# Start Super SOC Platform with Apache
# ============================================================

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Starting Super SOC Platform" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Apache service is running
$apacheService = Get-Service -Name "Apache2.4" -ErrorAction SilentlyContinue

if ($apacheService) {
    if ($apacheService.Status -eq "Running") {
        Write-Host "✅ Apache is already running" -ForegroundColor Green
    } else {
        Write-Host "Starting Apache service..." -ForegroundColor Yellow
        Start-Service -Name "Apache2.4"
        Start-Sleep -Seconds 2
        Write-Host "✅ Apache started" -ForegroundColor Green
    }
} else {
    Write-Host "❌ Apache service not found" -ForegroundColor Red
    Write-Host "Run setup-apache.ps1 first" -ForegroundColor Yellow
    pause
    exit 1
}

Write-Host ""
Write-Host "Starting FastAPI Backend..." -ForegroundColor Yellow

# Start FastAPI in background
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..'; .\venv\Scripts\python.exe run_gateway.py" -WindowStyle Normal

Start-Sleep -Seconds 3

Write-Host "✅ FastAPI Backend started" -ForegroundColor Green
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "✅ Super SOC Platform is Running!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 Access URLs:" -ForegroundColor Yellow
Write-Host "   Frontend:  http://localhost" -ForegroundColor Cyan
Write-Host "   API Docs:  http://localhost/docs" -ForegroundColor Cyan
Write-Host "   Health:    http://localhost/api/v1/health" -ForegroundColor Cyan
Write-Host ""
Write-Host "🛑 To stop:" -ForegroundColor Yellow
Write-Host "   Stop-Service Apache2.4" -ForegroundColor Cyan
Write-Host "   (Close the FastAPI terminal window)" -ForegroundColor Cyan
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan

# Open browser
Start-Process "http://localhost"

pause
