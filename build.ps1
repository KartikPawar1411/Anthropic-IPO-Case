# One command rebuilds everything from data/*.csv:
#   powershell -ExecutionPolicy Bypass -File build.ps1
# Needs Python 3.11+, Node 18+, and desktop Excel and PowerPoint (Windows) for the recalculation and image steps.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $MyInvocation.MyCommand.Path)

function Step($name, [scriptblock]$cmd) {
    Write-Host "==> $name" -ForegroundColor Cyan
    & $cmd
    if ($LASTEXITCODE -ne 0) { throw "$name failed" }
}

Step "Compute results"         { python src/ipo_case.py | Out-Null }
Step "Build Excel workbook"    { python build_workbook.py }
Step "Recalculate in Excel"    { powershell -NoProfile -ExecutionPolicy Bypass -File recalc.ps1 }
Step "Build deck"              { node build_deck.js }
Step "Build tearsheet"         { python build_tearsheet.py }
Step "Build design layer"      { python design/build_design.py }
Step "Write source register"   { python scripts/make_sources.py }
Step "Export README images"    { powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export_images.ps1 }
Step "Run tests"               { python -m pytest -q }
Write-Host "Build complete." -ForegroundColor Green
