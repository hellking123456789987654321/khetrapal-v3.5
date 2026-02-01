# ============================================================
# Stop Super SOC Platform
# ============================================================

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Stopping Super SOC Platform" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Stop Apache service
Write-Host "Stopping Apache service..." -ForegroundColor Yellow
Stop-Service -Name "Apache2.4" -ErrorAction SilentlyContinue
if ($?) {
    Write-Host "✅ Apache stopped" -ForegroundColor Green
} else {
    Write-Host "⚠️  Apache was not running or could not be stopped" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "⚠️  Note: Please manually close the FastAPI terminal window" -ForegroundColor Yellow
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "✅ Platform Stopped" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan

pause
