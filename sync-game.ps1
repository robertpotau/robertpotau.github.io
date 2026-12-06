<#
.SYNOPSIS
  Refreshes the playable copy of one (or all) featured game(s) inside this
  landing-page repo, then commits and pushes so GitHub Pages republishes.

.DESCRIPTION
  The source root is derived from this script's own location: the landing-page
  repo lives inside claude-projects, so the parent folder IS the source root.
  That keeps the script portable between the mini PC (user "Robert") and the
  Tower (user "PC") without any hard-coded home directory.

.PARAMETER Slug
  Folder name of the game under claude-projects/<slug> and games/<slug>.
  Omit to sync every game listed below.

.PARAMETER NoPush
  Stage and commit, but do not push. Useful for reviewing before publishing.

.EXAMPLE
  .\sync-game.ps1 -Slug fraccions
  .\sync-game.ps1
  .\sync-game.ps1 -Slug fraccions -NoPush
#>
param(
  [string]$Slug,
  [switch]$NoPush
)

$ErrorActionPreference = "Stop"

$here = $PSScriptRoot
$src  = Split-Path -Parent $here

if (-not (Test-Path -LiteralPath $src)) {
  Write-Error "Source root not found: $src"
}
Write-Output "Source root: $src"

# Games whose source folder under claude-projects has a different name than the slug.
$sourceFolder = @{ "al-mercat" = "joc-mercat"; "eines-del-taller" = "joc-eines"; "senyals-seguretat" = "joc-senyals-seguretat" }
# Extra folders that must NOT be published for a given game (sources, tools, backups).
$extraXD = @{ "eines-del-taller" = @("src","tools","_backup-original","raw"); "senyals-seguretat" = @("pictogrames","eines"); "energia-en-cadena" = @("fotos"); "whos-the-suspect" = @("src","tools","pictos") }
# Games whose source lives outside claude-projects (absolute path). biblioteca-magica: Drive copy (also has git).
$absSource = @{ "biblioteca-magica" = (Join-Path $env:USERPROFILE "Mi unidad (robertpotau@gmail.com)\_Claude projects\llibre-de-lectura") }
function Get-GameSrc([string]$g) {
  if ($absSource.ContainsKey($g)) { return $absSource[$g] }
  if ($sourceFolder.ContainsKey($g)) { return (Join-Path $src $sourceFolder[$g]) }
  return (Join-Path $src $g)
}

$games = @("calcuherois","aula-acollida","fraccions","lletra-a-lletra","ortografia","vistes","geometria","quina-hora-es","what-time-is-it","verbs-english","euroexplora","al-mercat","eines-del-taller","biblioteca-magica","senyals-seguretat","energia-en-cadena","whos-the-suspect")

if ($Slug) {
  if ($games -notcontains $Slug) {
    Write-Error "Unknown slug '$Slug'. Known games: $($games -join ', ')"
  }
  $targets = @($Slug)
} else {
  $targets = $games
}

# Verify every source folder exists BEFORE copying anything: robocopy /MIR
# against a missing source would empty the published copy.
$missing = @()
foreach ($g in $targets) {
  if (-not (Test-Path -LiteralPath (Get-GameSrc $g))) { $missing += $g }
}
if ($missing.Count -gt 0) {
  Write-Error "Source folder(s) not found under ${src}: $($missing -join ', '). Nothing was copied."
}

foreach ($g in $targets) {
  $dest = Join-Path $here "games\$g"
  New-Item -ItemType Directory -Force -Path $dest | Out-Null
  Write-Output "Syncing $g ..."
  $gsrc = Get-GameSrc $g
  $xd = @(".git","apk","backups","pdf") + $(if ($extraXD.ContainsKey($g)) { $extraXD[$g] } else { @() })
  if ($g -eq "biblioteca-magica") {
    # only the playable part: src/ + audio/ mp3 (no docs, tools, data, assets, json); keeps LLICENCIA-*.txt
    robocopy "$gsrc" "$dest" /E /MIR /XD .git .claude node_modules docs tools data assets apk `
      /XF *.md *.bat *.json *.py *.log .gitignore .gitattributes PROJECTE.md LICENSE `
      /NFL /NDL /NJH | Out-Null
  } else {
  robocopy "$gsrc" "$dest" /E /MIR `
    /XD $xd `
    /XF *.py *.md *.pdf *.bak* *_backup_* server.log *.txt review_svgs.html revisio_icones.html figures_revision*.html descarrega_landmarks.html manifest.json .gitignore icones-proposta.html icon-apk-fullbleed.svg `
    /NFL /NDL /NJH | Out-Null
  }
  # robocopy: 0-7 = success (0 = nothing to do), 8+ = real failure
  if ($LASTEXITCODE -ge 8) {
    Write-Error "robocopy failed for '$g' with exit code $LASTEXITCODE"
  }
}

Push-Location $here
try {
  foreach ($g in $targets) { git add -- "games/$g" }

  git diff --cached --quiet
  $hasStaged = ($LASTEXITCODE -ne 0)

  if ($hasStaged) {
    $msg = if ($Slug) { "Update $Slug game copy" } else { "Update all game copies" }
    git commit -m $msg | Out-Null
    if ($NoPush) {
      Write-Output "Committed. Not pushed (-NoPush). Run: git push origin main"
    } else {
      git push origin main
      Write-Output "Pushed. Live site will update at https://robertpotau.github.io/ shortly."
    }
  } else {
    Write-Output "No changes to publish."
  }
}
finally {
  Pop-Location
}
