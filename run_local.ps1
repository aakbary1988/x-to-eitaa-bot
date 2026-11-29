# اجرای محلی ربات (ویندوز)
# استفاده:  powershell -ExecutionPolicy Bypass -File .\run_local.ps1 --dry-run
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$BotArgs
)

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

if (-not (Test-Path ".env")) {
    Write-Host "فایل .env پیدا نشد. .env.example را به .env تغییر نام دهید و مقادیر را پر کنید." -ForegroundColor Yellow
    exit 1
}

Get-Content ".env" -Encoding UTF8 | ForEach-Object {
    $line = $_.Trim()
    if (-not $line -or $line.StartsWith("#")) { return }
    $parts = $line.Split("=", 2)
    if ($parts.Count -eq 2) {
        [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), "Process")
    }
}

$python = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "محیط مجازی پیدا نشد. اول این را اجرا کنید: py -3.11 -m venv .venv; .venv\Scripts\pip install -r requirements.txt" -ForegroundColor Yellow
    exit 1
}

& $python "main.py" @BotArgs
