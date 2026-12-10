param([Parameter(Mandatory=$true)][ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version)
$ErrorActionPreference='Stop'
$buildVersionDir=Join-Path (Get-Location) 'build/helper-metadata'
New-Item -ItemType Directory -Path $buildVersionDir -Force | Out-Null
$metadata=Join-Path $buildVersionDir 'helper-version.json'
@{version=$Version;protocol=1} | ConvertTo-Json -Compress | Set-Content -LiteralPath $metadata -Encoding utf8
python -m PyInstaller --noconfirm --clean --onefile --windowed --name EPU-Sync-Helper --paths epu-discord --paths sync-helper --add-data "$metadata;." sync-helper/helper.py
if($LASTEXITCODE -ne 0){throw 'The Windows helper could not be built'}
$helperExe=Join-Path (Get-Location) 'dist/EPU-Sync-Helper.exe'
if(-not (Test-Path -LiteralPath $helperExe) -or (Get-Item -LiteralPath $helperExe).Length -lt 1MB){throw 'The helper executable is missing or incomplete'}
$health=Join-Path $buildVersionDir 'packaged-health.json'
$probe=Start-Process -FilePath $helperExe -ArgumentList @('--health-check','--health-output',('"'+$health+'"')) -PassThru -Wait -WindowStyle Hidden
if($probe.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $health)){throw 'Packaged helper startup check failed'}
$healthData=Get-Content -LiteralPath $health -Raw | ConvertFrom-Json
if($healthData.version -ne $Version -or $healthData.protocol -ne 1){throw 'Packaged helper metadata mismatch'}
# Run the real stable launcher and managed Tk window in a private test home.
$smokeRoot=Join-Path $buildVersionDir ('smoke-'+[guid]::NewGuid().ToString('N'))
$priorLocalAppData=$env:LOCALAPPDATA
try {
  $env:LOCALAPPDATA=$smokeRoot
  $smoke=Start-Process -FilePath $helperExe -ArgumentList @('--background','--ui-smoke-test') -PassThru -WindowStyle Hidden
  if(-not $smoke.WaitForExit(90000)){Stop-Process -Id $smoke.Id -Force;throw 'Packaged launcher timed out'}
  if($smoke.ExitCode -ne 0){throw 'Packaged launcher/Tk smoke test failed'}
  $installed=Get-Content -LiteralPath (Join-Path $smokeRoot 'EPUGuildSync/app.json') -Raw | ConvertFrom-Json
  if($installed.current.version -ne $Version){throw 'Stable launcher did not accept its managed app'}
} finally {$env:LOCALAPPDATA=$priorLocalAppData}
$package=Join-Path (Get-Location) "dist/EPU-Sync-Helper-$Version.zip"
Compress-Archive -LiteralPath $helperExe,'sync-helper/README.md',$metadata -DestinationPath $package -Force
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip=[System.IO.Compression.ZipFile]::OpenRead($package)
try {
  if(-not ($zip.Entries.FullName -contains 'EPU-Sync-Helper.exe') -or -not ($zip.Entries.FullName -contains 'README.md') -or -not ($zip.Entries.FullName -contains 'helper-version.json')){throw 'Helper package is incomplete'}
} finally {$zip.Dispose()}
Write-Output "Built and verified EPU-Sync-Helper-$Version.zip"
