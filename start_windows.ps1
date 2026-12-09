$ErrorActionPreference = 'Continue'
Set-Location -LiteralPath $PSScriptRoot
Write-Host ''
Write-Host 'CAMPUS MENU' -ForegroundColor Cyan
Write-Host 'Starting the app. The browser will open when it is ready.'
Write-Host ''

if (Get-Command py -ErrorAction SilentlyContinue) {
    $pythonExe = 'py'
    $pythonArgs = @('-3')
} elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
    $pythonExe = 'python3'
    $pythonArgs = @()
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonExe = 'python'
    $pythonArgs = @()
} else {
    Write-Host 'Python was not found. Install Python 3.10+ from python.org/downloads.' -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit 1
}

$output = & $pythonExe @pythonArgs deploy.py 2>&1
$exitCode = $LASTEXITCODE
$text = ($output | Out-String)
Write-Host $text
if ($exitCode -ne 0) {
    Write-Host 'The app did not start. Send a screenshot of this window if you need help.' -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit $exitCode
}
if ($text -match 'http://127\.0\.0\.1:\d+') {
    $url = $Matches[0]
    Write-Host "Opening $url" -ForegroundColor Green
    try { Start-Process $url } catch { Write-Host "Open this URL in your browser: $url" }
} else {
    Write-Host 'The address was not printed. Check .runtime\app.log.' -ForegroundColor Yellow
}
Read-Host 'Press Enter to close this window (the app keeps running)'
