$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$repoRoot = Split-Path -Parent $PSScriptRoot

Push-Location $repoRoot
try {
    python -m compileall core hermes_bridge interfaces memory skills tests main.py run.py
    python -m unittest discover -s tests -v
}
finally {
    Pop-Location
}
