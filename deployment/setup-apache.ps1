# ============================================================
# Apache Deployment Scripts for Super SOC Platform
# ============================================================

# ==================== setup-apache.ps1 ====================
# Automated Apache setup script

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Super SOC Platform - Apache Deployment Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Variables
$APACHE_PATH = "C:\Apache24"
$PROJECT_ROOT = "C:\Users\abira\khetrapal-v3"
$VENV_PATH = "$PROJECT_ROOT\venv"

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "❌ This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    pause
    exit 1
}

Write-Host "✅ Running as Administrator" -ForegroundColor Green
Write-Host ""

# Step 1: Check if Apache is installed
Write-Host "Step 1: Checking Apache installation..." -ForegroundColor Yellow
if (Test-Path "$APACHE_PATH\bin\httpd.exe") {
    Write-Host "✅ Apache found at: $APACHE_PATH" -ForegroundColor Green
} else {
    Write-Host "❌ Apache not found at: $APACHE_PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please download and install Apache from:" -ForegroundColor Yellow
    Write-Host "https://www.apachelounge.com/download/" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Extract to C:\Apache24 and run this script again." -ForegroundColor Yellow
    pause
    exit 1
}
Write-Host ""

# Step 2: Create log directory
Write-Host "Step 2: Creating log directory..." -ForegroundColor Yellow
$logDir = "$PROJECT_ROOT\deployment\logs"
if (-not (Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir -Force | Out-Null
    Write-Host "✅ Created: $logDir" -ForegroundColor Green
} else {
    Write-Host "✅ Log directory exists" -ForegroundColor Green
}
Write-Host ""

# Step 3: Install mod_wsgi
Write-Host "Step 3: Installing mod_wsgi..." -ForegroundColor Yellow
& "$VENV_PATH\Scripts\python.exe" -m pip install mod_wsgi-httpd mod_wsgi
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ mod_wsgi installed" -ForegroundColor Green
} else {
    Write-Host "⚠️  mod_wsgi installation had issues, continuing..." -ForegroundColor Yellow
}
Write-Host ""

# Step 4: Copy virtual host configuration
Write-Host "Step 4: Configuring Apache virtual hosts..." -ForegroundColor Yellow
$vhostSource = "$PROJECT_ROOT\deployment\httpd-vhosts.conf"
$vhostDest = "$APACHE_PATH\conf\extra\httpd-vhosts.conf"

if (Test-Path $vhostSource) {
    Copy-Item -Path $vhostSource -Destination $vhostDest -Force
    Write-Host "✅ Virtual host configuration copied" -ForegroundColor Green
} else {
    Write-Host "❌ Source configuration not found: $vhostSource" -ForegroundColor Red
}
Write-Host ""

# Step 5: Backup and update httpd.conf
Write-Host "Step 5: Updating Apache main configuration..." -ForegroundColor Yellow
$httpdConf = "$APACHE_PATH\conf\httpd.conf"
$httpdBackup = "$APACHE_PATH\conf\httpd.conf.backup"

# Create backup
Copy-Item -Path $httpdConf -Destination $httpdBackup -Force
Write-Host "✅ Backed up httpd.conf to httpd.conf.backup" -ForegroundColor Green

# Read configuration
$config = Get-Content $httpdConf

# Modules to enable
$modulesToEnable = @(
    "LoadModule proxy_module modules/mod_proxy.so",
    "LoadModule proxy_http_module modules/mod_proxy_http.so",
    "LoadModule rewrite_module modules/mod_rewrite.so",
    "LoadModule headers_module modules/mod_headers.so",
    "LoadModule expires_module modules/mod_expires.so",
    "LoadModule deflate_module modules/mod_deflate.so"
)

$modified = $false
foreach ($module in $modulesToEnable) {
    $pattern = "^#\s*$module"
    if ($config -match $pattern) {
        $config = $config -replace $pattern, $module
        $modified = $true
        Write-Host "✅ Enabled: $module" -ForegroundColor Green
    }
}

# Enable virtual hosts
$vhostInclude = "Include conf/extra/httpd-vhosts.conf"
if ($config -match "^#\s*$vhostInclude") {
    $config = $config -replace "^#\s*$vhostInclude", $vhostInclude
    $modified = $true
    Write-Host "✅ Enabled virtual hosts" -ForegroundColor Green
}

if ($modified) {
    $config | Set-Content $httpdConf
    Write-Host "✅ Apache configuration updated" -ForegroundColor Green
} else {
    Write-Host "ℹ️  No configuration changes needed" -ForegroundColor Cyan
}
Write-Host ""

# Step 6: Test Apache configuration
Write-Host "Step 6: Testing Apache configuration..." -ForegroundColor Yellow
& "$APACHE_PATH\bin\httpd.exe" -t
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Apache configuration is valid" -ForegroundColor Green
} else {
    Write-Host "❌ Apache configuration has errors" -ForegroundColor Red
    Write-Host "Check the output above for details" -ForegroundColor Yellow
    pause
    exit 1
}
Write-Host ""

# Step 7: Install Apache as service
Write-Host "Step 7: Installing Apache as Windows service..." -ForegroundColor Yellow
& "$APACHE_PATH\bin\httpd.exe" -k install
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Apache service installed" -ForegroundColor Green
} else {
    Write-Host "⚠️  Apache service may already be installed" -ForegroundColor Yellow
}
Write-Host ""

# Step 8: Start Apache service
Write-Host "Step 8: Starting Apache service..." -ForegroundColor Yellow
Start-Service -Name "Apache2.4" -ErrorAction SilentlyContinue
if ($?) {
    Write-Host "✅ Apache service started" -ForegroundColor Green
} else {
    Write-Host "⚠️  Could not start Apache service automatically" -ForegroundColor Yellow
    Write-Host "Try: net start Apache2.4" -ForegroundColor Cyan
}
Write-Host ""

# Step 9: Start FastAPI backend
Write-Host "Step 9: Starting FastAPI backend..." -ForegroundColor Yellow
Write-Host "ℹ️  You need to keep the backend running separately" -ForegroundColor Cyan
Write-Host "Run in another terminal: .\venv\Scripts\python.exe run_gateway.py" -ForegroundColor Cyan
Write-Host ""

# Summary
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "✅ Apache Deployment Setup Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 Access your application at:" -ForegroundColor Yellow
Write-Host "   Frontend:  http://localhost" -ForegroundColor Cyan
Write-Host "   API:       http://localhost/api" -ForegroundColor Cyan
Write-Host "   Docs:      http://localhost/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "📝 Important Next Steps:" -ForegroundColor Yellow
Write-Host "1. Start the FastAPI backend:" -ForegroundColor White
Write-Host "   .\venv\Scripts\python.exe run_gateway.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Check Apache status:" -ForegroundColor White
Write-Host "   Get-Service Apache2.4" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. View logs:" -ForegroundColor White
Write-Host "   Get-Content C:\Apache24\logs\error.log -Tail 50" -ForegroundColor Cyan
Write-Host ""
Write-Host "4. Restart Apache if needed:" -ForegroundColor White
Write-Host "   Restart-Service Apache2.4" -ForegroundColor Cyan
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
pause
