# For the author of the mod, not for players: builds the car with the installer, then packs it into one ready-to-play ZIP (cherrier_rally2.zip, at the root of this folder).
# Players drop that ZIP in their BeamNG mods folder.   Options: -Game <game folder>  -Out <zip to write>
param([string]$Game = '', [string]$Out = '')
$ErrorActionPreference = 'Stop'; $root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
if (-not $Out) { $Out = Join-Path $root 'cherrier_rally2.zip' }
$build = Join-Path ([IO.Path]::GetTempPath()) ('cherrier_rally2_zip_' + (Get-Date -Format yyyyMMdd_HHmmss)); $part = "$Out.part"; $code = 1
try {
    & (Join-Path $root 'installer/install.ps1') -Game $Game -Target $build
    if ($LASTEXITCODE -ne 0) { throw 'The car could not be built, see the message above.' }
    # Every file the recipe makes must be there, or the car would be incomplete in the game
    $want = @(); foreach ($line in [IO.File]::ReadAllLines((Join-Path $root 'installer/recipe.txt'))) { $c = $line.Split("`t"); if ($c[0] -eq 'J' -or $c[0] -eq 'M') { $want += $c[1] } elseif ($c[0] -eq 'B') { $want += $c[2] } }
    foreach ($w in $want) { if (-not [IO.File]::Exists([IO.Path]::Combine($build, $w))) { throw "File missing from the car: $w" } }
    Write-Host ''; Write-Host 'Packing the ZIP...'
    if ([IO.File]::Exists($part)) { [IO.File]::Delete($part) }
    $zip = [IO.Compression.ZipFile]::Open($part, 'Create')
    try {
        # Names use / and start at vehicles/ or art/: this is what the game expects
        foreach ($f in [IO.Directory]::GetFiles($build, '*', 'AllDirectories')) { $n = $f.Substring($build.Length + 1).Replace('\', '/'); [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $f, $n, 'Optimal') }
        $count = [IO.Directory]::GetFiles($build, '*', 'AllDirectories').Length
    } finally { $zip.Dispose() }
    if ([IO.File]::Exists($Out)) { [IO.File]::Delete($Out) }; [IO.File]::Move($part, $Out)
    Write-Host ('ZIP ready: {0} ({1} files, {2:N0} MB)' -f $Out, $count, ((Get-Item -LiteralPath $Out).Length / 1MB)) -ForegroundColor Green
    Write-Host 'Test it before sharing: move mods\unpacked\cherrier_rally2 out of the mods folder, put this ZIP in mods, start the game.'; $code = 0
} catch { Write-Host "ZIP not made. $($_.Exception.Message)" -ForegroundColor Red
} finally { foreach ($d in $build, "$build.new") { if (Test-Path -LiteralPath $d) { Remove-Item -LiteralPath $d -Recurse -Force -ErrorAction SilentlyContinue } }; if ([IO.File]::Exists($part)) { [IO.File]::Delete($part) } }
exit $code
