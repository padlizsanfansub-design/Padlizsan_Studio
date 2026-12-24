# Runs outside the application folder. The started Studio has already verified the GitHub asset.
# Avoid touching the user's home directory, settings, images or translation history.
param(
    [Parameter(Mandatory=$true)][string]$AppRoot,
    [Parameter(Mandatory=$true)][string]$Stage,
    [Parameter(Mandatory=$true)][int]$StudioPid
)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath($AppRoot).TrimEnd('\')
$staging = [IO.Path]::GetFullPath($Stage).TrimEnd('\')
$parent = [IO.Path]::GetDirectoryName($root)
$incoming = Join-Path $staging 'PadlizsanStudio'
$exeName = 'PadlizsanStudio.exe'
$marker = '.studio-app-ready'
$manifest = 'studio_release.json'
$resultFile = Join-Path $parent '.studio-update-result.json'
$backup = Join-Path $parent ('.padlizsan-backup-' + [Guid]::NewGuid().ToString('N'))
$swappedOld = $false
$swappedNew = $false
$didLaunch = $false
$version = ''
$validPaths = $false
$canRestart = $false
function Write-Result([bool]$ok, [string]$msg) {
    try {
        $value = @{ ok=$ok; message=$msg; version=$version; backup= $(if ($swappedOld) {$backup} else {''}) }
        $json = $value | ConvertTo-Json -Compress
        [IO.File]::WriteAllText($resultFile,$json,[Text.UTF8Encoding]::new($false))
    } catch { }
}
function Start-Studio([string]$dir) {
    Start-Process -FilePath (Join-Path $dir $exeName) -WorkingDirectory $dir -PassThru
}
function Test-App([string]$dir) {
    if (-not (Test-Path -LiteralPath (Join-Path $dir $exeName) -PathType Leaf) -or
        -not (Test-Path -LiteralPath (Join-Path $dir $marker) -PathType Leaf) -or
        -not (Test-Path -LiteralPath (Join-Path $dir $manifest) -PathType Leaf)) {
        throw 'A teljes alkalmazasmappa nem talalhato.'
    }
}
try {
    if ([IO.Path]::GetFileName($root) -ne 'PadlizsanStudio' -or
        [IO.Path]::GetDirectoryName($staging) -ne $parent -or
        -not [IO.Path]::GetFileName($staging).StartsWith('.padlizsan-update-') -or
        $root -eq $staging) {
        throw 'Ervenytelen frissitesi utvonal.'
    }
    foreach ($directory in @($root,$staging,$incoming)) {
        $item = Get-Item -LiteralPath $directory -Force
        if (-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw 'A frissitesi mappa nem normal konyvtar.'
        }
    }
    Test-App $root
    Test-App $incoming
    $validPaths = $true
    $meta = Get-Content -LiteralPath (Join-Path $incoming $manifest) -Raw | ConvertFrom-Json
    if ($meta.schema -ne 1 -or $meta.platform -ne 'windows-x64' -or $meta.entry -ne $exeName) {
        throw 'Ervenytelen frissitesi manifest.'
    }
    $version = [string]$meta.version
    # Wait for the initiating Studio to release its loaded files; do not kill it.
    $oldProcess = Get-Process -Id $StudioPid -ErrorAction SilentlyContinue
    if ($null -ne $oldProcess -and -not $oldProcess.HasExited) {
        if (-not $oldProcess.WaitForExit(90000)) { throw 'A Studio meg fut. Zard be es probald ujra.' }
    }
    $canRestart = $true
    # Atomic directory moves on the same volume. Other running instances cause a safe failure.
    [IO.Directory]::Move($root,$backup)
    $swappedOld = $true
    [IO.Directory]::Move($incoming,$root)
    $swappedNew = $true
    $check = Start-Process -FilePath (Join-Path $root $exeName) -ArgumentList '--studio-build-check' -WorkingDirectory $root -PassThru
    if (-not $check.WaitForExit(90000)) {
        $check.Kill()
        $check.WaitForExit()
        throw 'Az uj program inditasi tesztje idotullepes miatt sikertelen.'
    }
    if ($check.ExitCode -ne 0) { throw 'Az uj program inditasi tesztje sikertelen.' }
    # Keep the backup; never delete existing installations or personal files.
    Write-Result $true 'A frissites sikerult.'
    $new = Start-Studio $root
    $didLaunch = $true
    if ($new.WaitForExit(3000) -and $new.ExitCode -ne 0) {
        $didLaunch = $false
        throw 'Az uj Studio nem tudott elindulni.'
    }
    exit 0
} catch {
    $msg = $_.Exception.Message
    try {
        if ($swappedNew -and -not $didLaunch -and (Test-Path -LiteralPath $root -PathType Container)) {
            $failed = Join-Path $staging ('failed-app-' + [Guid]::NewGuid().ToString('N'))
            [IO.Directory]::Move($root,$failed)
            $swappedNew = $false
        }
        if ($swappedOld -and -not (Test-Path -LiteralPath $root) -and (Test-Path -LiteralPath $backup -PathType Container)) {
            [IO.Directory]::Move($backup,$root)
            $swappedOld = $false
        }
    } catch {
        $msg += ' | Visszaallitas hiba: ' + $_.Exception.Message
    }
    if ($validPaths) {
        Write-Result $false $msg
        if ($canRestart -and -not $didLaunch -and (Test-Path -LiteralPath (Join-Path $root $exeName) -PathType Leaf)) {
            try { [void](Start-Studio $root) } catch { }
        }
    }
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $notice = 'A Padlizsan Studio frissitese nem sikerult.' + [Environment]::NewLine + $msg +
                  [Environment]::NewLine + 'A korabbi verzio mentese (ha keszult): ' + $backup
        [void][System.Windows.Forms.MessageBox]::Show($notice,'Padlizsan Studio')
    } catch {}
    exit 1
}
