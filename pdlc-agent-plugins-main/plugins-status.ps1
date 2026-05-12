$ErrorActionPreference = "Stop"

function Get-BashPath {
    $bashCmd = Get-Command bash -ErrorAction SilentlyContinue
    if (-not $bashCmd) {
        Write-Error "bash was not found on PATH. Install Git Bash and re-run."
        exit 1
    }
    return $bashCmd.Source
}

function Convert-ToPosixPath([string]$PathValue) {
    if ($PathValue -match "^[A-Za-z]:\\") {
        $drive = $PathValue.Substring(0, 1).ToLowerInvariant()
        $rest = $PathValue.Substring(2) -replace "\\", "/"
        return "/$drive/$rest"
    }
    return ($PathValue -replace "\\", "/")
}

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$bashScript = Convert-ToPosixPath (Join-Path $scriptRoot "plugins-status.sh")
$bashExe = Get-BashPath

& $bashExe $bashScript @args
exit $LASTEXITCODE
