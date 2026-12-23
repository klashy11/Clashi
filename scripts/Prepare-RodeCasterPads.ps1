<#
.SYNOPSIS
  Prepares a Windows folder layout and checklist for RØDECaster Duo SMART Pads.

.DESCRIPTION
  Creates Bank01-Bank08 / Pad1-Pad6 folders, validates staged MP3/WAV files,
  optionally opens the RØDECaster App download page, and prints next steps.
  Actual pad assignment must be done in the RØDECaster App (Customize SMART Pads)
  or by recording on the device — Rode does not expose a CLI for pad uploads.

.PARAMETER PadsRoot
  Folder that will hold staged audio. Default: .\RodeCasterPads next to this script's repo root.

.PARAMETER OpenDownload
  Open the official Windows RØDECaster App download in the browser.

.EXAMPLE
  .\scripts\Prepare-RodeCasterPads.ps1
  .\scripts\Prepare-RodeCasterPads.ps1 -OpenDownload
#>
[CmdletBinding()]
param(
  [string]$PadsRoot = "",
  [switch]$OpenDownload
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not $PadsRoot) {
  $PadsRoot = Join-Path $repoRoot "RodeCasterPads"
}

$downloadPage = "https://rode.com/en-us/apps/rodecaster-app"
$downloadZip = "https://update.rode.com/rc-app/RODECaster_App_WIN.zip"
$guideDoc = Join-Path $repoRoot "docs\rodecaster-duo\SMART-PADS-WINDOWS-SETUP.md"

Write-Host ""
Write-Host "RØDECaster Duo SMART Pads helper" -ForegroundColor Cyan
Write-Host "Pads root: $PadsRoot"
Write-Host ""

New-Item -ItemType Directory -Force -Path $PadsRoot | Out-Null

1..8 | ForEach-Object {
  $bank = Join-Path $PadsRoot ("Bank{0:D2}" -f $_)
  New-Item -ItemType Directory -Force -Path $bank | Out-Null
  1..6 | ForEach-Object {
    $pad = Join-Path $bank ("Pad{0}" -f $_)
    New-Item -ItemType Directory -Force -Path $pad | Out-Null
    $readme = Join-Path $pad "PUT-MP3-OR-WAV-HERE.txt"
    if (-not (Test-Path $readme)) {
      @(
        "Put one MP3 or WAV file in this folder for this pad.",
        "Then open RØDECaster App → Customize SMART Pads → drag the file onto the pad.",
        "Suggested modes: One Shot for stings/SFX, Toggle+Loop for music beds."
      ) | Set-Content -Path $readme -Encoding UTF8
    }
  }
}

$exampleBank = Join-Path $PadsRoot "Bank01\_SUGGESTED-LAYOUT.txt"
@(
  "Bank 1 suggested layout (edit names to match your show):",
  "  Pad1 = Intro sting     (One Shot)",
  "  Pad2 = Outro sting     (One Shot)",
  "  Pad3 = Laugh SFX       (One Shot)",
  "  Pad4 = Applause SFX    (One Shot)",
  "  Pad5 = Music bed       (Toggle + Loop)",
  "  Pad6 = Transition hit  (One Shot)",
  "",
  "Remember: Duo has 6 pads + 2 bank buttons (8 banks total = 48 actions)."
) | Set-Content -Path $exampleBank -Encoding UTF8

Write-Host "Created folders Bank01-Bank08 with Pad1-Pad6 under each." -ForegroundColor Green

$audio = Get-ChildItem -Path $PadsRoot -Recurse -File -Include *.mp3,*.wav -ErrorAction SilentlyContinue
$other = Get-ChildItem -Path $PadsRoot -Recurse -File -ErrorAction SilentlyContinue |
  Where-Object {
    $_.Name -notin @("PUT-MP3-OR-WAV-HERE.txt", "_SUGGESTED-LAYOUT.txt") -and
    $_.Extension -notin @(".mp3", ".wav", ".txt")
  }

Write-Host ""
Write-Host ("Staged MP3/WAV files: {0}" -f $audio.Count)
if ($audio) {
  $audio | ForEach-Object { Write-Host ("  - {0}" -f $_.FullName.Substring($PadsRoot.Length).TrimStart("\")) }
}

if ($other) {
  Write-Host ""
  Write-Host "Unsupported files (Duo accepts MP3/WAV only):" -ForegroundColor Yellow
  $other | ForEach-Object { Write-Host ("  - {0}" -f $_.FullName) }
}

Write-Host ""
Write-Host "Next steps on this Windows PC:" -ForegroundColor Cyan
Write-Host "  1) Drop one MP3/WAV into each Pad folder you want to use."
Write-Host "  2) Install RØDECaster App if needed:"
Write-Host "       $downloadZip"
Write-Host "  3) Connect Duo by USB → open app → Customize SMART Pads."
Write-Host "  4) Clear non-Sound pads, then drag each file onto the matching pad."
Write-Host "  5) Set playback mode, rename pads, exit Transfer Mode, test on hardware."
Write-Host ""
if (Test-Path $guideDoc) {
  Write-Host "Full guide: $guideDoc"
}

$checklist = Join-Path $PadsRoot "CHECKLIST.txt"
@(
  "RØDECaster Duo SMART Pads checklist",
  "===================================",
  "[ ] RØDECaster App installed (Windows 10 1803+)",
  "[ ] Duo connected by USB; firmware updated if prompted",
  "[ ] Not live / not recording (Transfer Mode blocks audio)",
  "[ ] Clips converted to MP3 or WAV",
  "[ ] Bank 1 pads 1-6 loaded and named",
  "[ ] Playback modes set (One Shot / Toggle / Hold / Loop)",
  "[ ] SMART Pads channel assigned to a fader in Audio Setup",
  "[ ] Test each pad on the hardware before going live",
  "",
  "App page: $downloadPage",
  "Windows zip: $downloadZip",
  "Guide: docs/rodecaster-duo/SMART-PADS-WINDOWS-SETUP.md"
) | Set-Content -Path $checklist -Encoding UTF8

Write-Host "Checklist written: $checklist"
Write-Host ""

if ($OpenDownload) {
  Start-Process $downloadPage
  Write-Host "Opened download page in your browser."
}

Write-Host "Done." -ForegroundColor Green
