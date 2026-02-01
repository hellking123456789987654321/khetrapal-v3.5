# ============================================================
# XAMPP Deployment - Quick Apache Setup
# ============================================================

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Super SOC Platform - XAMPP Deployment" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

$xamppPath = "C:\xampp"
$htdocsPath = "$xamppPath\htdocs\supersoc"

# Check if XAMPP is installed
if (Test-Path "$xamppPath\apache\bin\httpd.exe") {
    Write-Host "✅ XAMPP found at: $xamppPath" -ForegroundColor Green
} else {
    Write-Host "❌ XAMPP not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install XAMPP from:" -ForegroundColor Yellow
    Write-Host "https://www.apachefriends.org/download.html" -ForegroundColor Cyan
    Write-Host ""
    pause
    exit 1
}

Write-Host ""
Write-Host "Setting up Super SOC in XAMPP..." -ForegroundColor Yellow

# Create directory in htdocs
if (-not (Test-Path $htdocsPath)) {
    New-Item -ItemType Directory -Path $htdocsPath -Force | Out-Null
    Write-Host "✅ Created directory: $htdocsPath" -ForegroundColor Green
}

# Copy frontend files
Write-Host "Copying frontend files..." -ForegroundColor Yellow
Copy-Item -Path "$PSScriptRoot\..\frontend\*" -Destination $htdocsPath -Recurse -Force
Write-Host "✅ Frontend files copied" -ForegroundColor Green

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📝 Next Steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Start Apache in XAMPP Control Panel" -ForegroundColor White
Write-Host "   Run: C:\xampp\xampp-control.exe" -ForegroundColor Cyan
Write-Host "   Click 'Start' next to Apache" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Start FastAPI Backend:" -ForegroundColor White
Write-Host "   .\venv\Scripts\python.exe run_gateway.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Access Application:" -ForegroundColor White
Write-Host "   Frontend: http://localhost/supersoc" -ForegroundColor Cyan
Write-Host "   API:      http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan

# Ask to open XAMPP Control Panel
$response = Read-Host "Open XAMPP Control Panel now? (Y/N)"
if ($response -eq "Y" -or $response -eq "y") {
    Start-Process "$xamppPath\xampp-control.exe"
}

pause
