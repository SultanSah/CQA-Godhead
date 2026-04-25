param(
    [switch]$ResetState
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$repoRoot = Split-Path -Parent $PSScriptRoot

function Remove-IfExists {
    param([string]$PathValue)
    if (Test-Path -LiteralPath $PathValue) {
        Remove-Item -LiteralPath $PathValue -Recurse -Force
    }
}

Get-ChildItem -Path $repoRoot -Recurse -Directory -Force |
    Where-Object { $_.Name -eq "__pycache__" } |
    ForEach-Object { Remove-Item -LiteralPath $_.FullName -Recurse -Force }

Remove-IfExists (Join-Path $repoRoot ".playwright-mcp")
Remove-IfExists (Join-Path $repoRoot "output\runtime_logs")

if ($ResetState) {
    Remove-IfExists (Join-Path $repoRoot "data\hermes_home")
    Get-ChildItem -Path (Join-Path $repoRoot "data") -File -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '\.db(|-shm|-wal)$' } |
        ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force }
}
