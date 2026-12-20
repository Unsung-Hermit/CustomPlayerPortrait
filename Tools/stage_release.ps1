# Stage a Nexus Main-file tree under dist\CustomPlayerPortrait\
# Contents match Custom Player Portrait 1.4 ZIP (14 shipped files only).
# Excludes: Tools\bake_portrait.py, QUARANTINE.md, .gitignore, this script, *.zip.
# Does not rebuild bake_portrait.exe or the pak.
$ErrorActionPreference = "Stop"
$Tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Split-Path -Parent $Tools
$DistRoot = Join-Path $Root "dist"
$Stage = Join-Path $DistRoot "CustomPlayerPortrait"

function Copy-FileTo([string]$Src, [string]$DestDir) {
    if (-not (Test-Path -LiteralPath $Src)) {
        throw "Missing required file: $Src"
    }
    New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
    Copy-Item -LiteralPath $Src -Destination (Join-Path $DestDir (Split-Path -Leaf $Src)) -Force
}

Write-Host "Staging -> $Stage"
if (Test-Path -LiteralPath $DistRoot) {
    Remove-Item -LiteralPath $DistRoot -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $Stage | Out-Null

# Root shipped files
Copy-FileTo (Join-Path $Root "README.md") $Stage
Copy-FileTo (Join-Path $Root "mod.json") $Stage
Copy-FileTo (Join-Path $Root "bake_portrait.bat") $Stage

# Pak
$PaksDest = Join-Path $Stage "Paks"
Copy-FileTo (Join-Path $Root "Paks\CustomPlayerPortrait.pak") $PaksDest

# Resources
$ResourcesDest = Join-Path $Stage "Resources"
Copy-FileTo (Join-Path $Root "Resources\Icon128.png") $ResourcesDest
Copy-FileTo (Join-Path $Root "Resources\portrait.jpg") $ResourcesDest

# Tools — shipped runtime only (no .py, no stage_release.ps1)
$ToolsDest = Join-Path $Stage "Tools"
$toolFiles = @(
    "bake_portrait.exe",
    "repak.exe",
    "repak_LICENSE-MIT.txt",
    "repak_LICENSE-APACHE.txt"
)
foreach ($name in $toolFiles) {
    Copy-FileTo (Join-Path $Tools $name) $ToolsDest
}

$CookedDest = Join-Path $ToolsDest "cooked"
Copy-FileTo (Join-Path $Tools "cooked\Commander_Pilot.uasset") $CookedDest
Copy-FileTo (Join-Path $Tools "cooked\Commander_Pilot.uexp") $CookedDest

$InputDest = Join-Path $ToolsDest "pak_template\MW5Mercs\Config\Input"
$TagsDest = Join-Path $ToolsDest "pak_template\MW5Mercs\Config\Tags"
Copy-FileTo (Join-Path $Tools "pak_template\MW5Mercs\Config\Input\CustomPlayerPortraitInput.ini") $InputDest
Copy-FileTo (Join-Path $Tools "pak_template\MW5Mercs\Config\Tags\CustomPlayerPortraitTags.ini") $TagsDest

$staged = @(Get-ChildItem -LiteralPath $Stage -Recurse -File)
if ($staged.Count -ne 14) {
    throw "Expected 14 staged files, found $($staged.Count)"
}
$forbidden = $staged | Where-Object {
    $_.Name -eq "bake_portrait.py" -or
    $_.Name -eq "QUARANTINE.md" -or
    $_.Name -eq ".gitignore" -or
    $_.Name -eq "stage_release.ps1" -or
    $_.Extension -eq ".zip"
}
if ($forbidden) {
    throw ("Forbidden files in dist: " + (($forbidden | ForEach-Object { $_.FullName }) -join ", "))
}

Write-Host "Done. Tree:"
$staged |
    ForEach-Object { $_.FullName.Substring($Stage.Length + 1) } |
    Sort-Object
Write-Host ""
Write-Host "This tree is for git / quarantine match against the Nexus Main file (1.4)."
Write-Host "(Tracked in git; *.zip stays gitignored. Do not re-upload the Main file for this repo setup.)"
Write-Host "(ZIP top-level folder if ever packed: CustomPlayerPortrait\)"
