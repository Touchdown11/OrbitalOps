$ErrorActionPreference = "Stop"

# Locate the repository using this script's location.
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$frontend = Join-Path $projectRoot "frontend"

function Invoke-Checked {
    param(
        [string]$Label,
        [scriptblock]$Command
    )

    Write-Host "`n=== $Label ===" -ForegroundColor Cyan

    & $Command

    if ($LASTEXITCODE -ne 0) {
        throw "$Label failed with exit code $LASTEXITCODE."
    }
}

if (-not (Test-Path $python)) {
    throw "Python environment not found. Create .venv and install the project first."
}

if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
    throw "npm.cmd was not found. Install Node.js and reopen the terminal."
}

Push-Location $projectRoot

try {
    Invoke-Checked "Python dependency consistency" {
        & $python -m pip check
    }

    Invoke-Checked "Python tests" {
        & $python -m pytest -q
    }

    Push-Location $frontend

    try {
        Invoke-Checked "Frontend tests" {
            npm.cmd test
        }

        Invoke-Checked "Frontend production build" {
            npm.cmd run build
        }
    }
    finally {
        Pop-Location
    }

    Write-Host "`nAll verification checks passed." -ForegroundColor Green
}
finally {
    Pop-Location
}