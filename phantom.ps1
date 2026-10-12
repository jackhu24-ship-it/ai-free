# =============================================================================
# PHANToM Grid: Master CLI PowerShell Entrypoint
# =============================================================================
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$scriptPath = Join-Path $PSScriptRoot "phantom_cli.py"
python $scriptPath @args
