[CmdletBinding()]
param(
    [ValidateRange(2014, 2026)][int]$Year,
    [ValidateSet(1, 2)][int]$Paper
)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $launcher = Get-Command py -ErrorAction SilentlyContinue
    $versionArgs = @('-3')
    if (-not $launcher) {
        $launcher = Get-Command python -ErrorAction Stop
        $versionArgs = @()
    }
    & $launcher.Source @versionArgs -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.11 or later is required.' }
    $venv = Join-Path $PSScriptRoot '.venv'
    $interpreter = if ($IsWindows -or $env:OS -eq 'Windows_NT') {
        Join-Path $venv 'Scripts/python.exe'
    } else {
        Join-Path $venv 'bin/python'
    }
    if (-not (Test-Path -LiteralPath $interpreter)) {
        & $launcher.Source @versionArgs -m venv $venv
        if ($LASTEXITCODE -ne 0) { throw 'The local Python environment could not be created.' }
    }
    & $interpreter -m pip --disable-pip-version-check install -r (Join-Path $PSScriptRoot 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'The PDF dependency could not be installed.' }
    $selection = @()
    if ($PSBoundParameters.ContainsKey('Year')) { $selection += @('--year', $Year) }
    if ($PSBoundParameters.ContainsKey('Paper')) { $selection += @('--paper', $Paper) }
    $report = & $interpreter (Join-Path $PSScriptRoot 'tools/build_papers.py') @selection
    $code = $LASTEXITCODE
    $report | Out-Host
    if ($code -ne 0) { throw "The paper build returned exit code $code. Completed files are in the papers folder." }
    if (Get-Command Set-Clipboard -ErrorAction SilentlyContinue) { $report | Set-Clipboard }
} finally {
    Pop-Location
}
