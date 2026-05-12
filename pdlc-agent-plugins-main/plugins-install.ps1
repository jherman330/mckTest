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
    if ([string]::IsNullOrWhiteSpace($PathValue)) {
        return $PathValue
    }
    if ($PathValue -match "^[A-Za-z]:\\") {
        $drive = $PathValue.Substring(0, 1).ToLowerInvariant()
        $rest = $PathValue.Substring(2) -replace "\\", "/"
        return "/$drive/$rest"
    }
    return ($PathValue -replace "\\", "/")
}

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$bashScript = Convert-ToPosixPath (Join-Path $scriptRoot "plugins-install.sh")
$forwardedArgs = @()

for ($i = 0; $i -lt $args.Count; $i++) {
    $argValue = [string]$args[$i]
    if ($argValue -eq "--project" -and ($i + 1) -lt $args.Count) {
        $forwardedArgs += $argValue
        $nextArg = [string]$args[$i + 1]
        if (-not $nextArg.StartsWith("--")) {
            $forwardedArgs += Convert-ToPosixPath $nextArg
            $i++
            continue
        }
        continue
    }
    $forwardedArgs += $argValue
}

$bashExe = Get-BashPath
& $bashExe $bashScript @forwardedArgs
exit $LASTEXITCODE
