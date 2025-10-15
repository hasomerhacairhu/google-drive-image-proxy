# Run tests using the venv Python in PowerShell
Set-StrictMode -Version Latest
if (-Not (Test-Path -Path .venv\Scripts\python.exe)) {
    Write-Error "Virtualenv not found. Create one first: python -m venv .venv"
    exit 1
}
. .venv\Scripts\Activate.ps1
pytest -q
