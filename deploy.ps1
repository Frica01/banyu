$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
python deploy.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
