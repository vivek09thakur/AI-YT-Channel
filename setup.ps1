<#
.SYNOPSIS
  Sets this project up from scratch on Windows: checks the tools, makes .venv, installs every pipeline requirement,
  installs the dashboard, writes dashboard\.env.local from the example, and (optional) pushes a NAME=value file of
  secrets and variables to the GitHub repo with the gh CLI.

.DESCRIPTION
  The workflows on GitHub need none of this; it is for running the pipelines and the dashboard on your PC and for
  entering all the repo secrets in one go. Safe to run again: every step skips what already exists.

.PARAMETER Secrets
  Path to a NAME=value file (one per line, # comments allowed). Every line becomes a repo secret with
  `gh secret set`, except the five names that are repo variables (AZURE_SPEECH_REGION, ACTIONS_INCLUDED_MINUTES,
  ACTIONS_ALLOW_OVERAGE, IG_GRAPH_HOST, DASHBOARD_ACCOUNTS), which go through `gh variable set`. Needs `gh auth login`
  first. The file is git-ignored as secrets.env; delete it afterwards.

.PARAMETER Repo
  owner/name of the GitHub repo for -Secrets. Default: the origin remote of this checkout.

.PARAMETER MetaAI
  Also install the Meta AI browser stack (npm package agent-browser 0.45.0 + its Chromium, and Playwright's Chromium
  for the fact video). Only needed to run the fact / mythology pipelines or the Learn notes locally.

.PARAMETER SkipDashboard
  Do not run npm install in dashboard\.

.PARAMETER Python
  Python executable to build the venv with. Default: the first of py -3.12, py -3.11, python on PATH that is 3.11+.

.EXAMPLE
  .\setup.ps1
  .\setup.ps1 -MetaAI
  .\setup.ps1 -Secrets .\secrets.env -Repo owner/AI-YT-Channel
#>
[CmdletBinding()]
param(
  [string]$Secrets,
  [string]$Repo,
  [switch]$MetaAI,
  [switch]$SkipDashboard,
  [string]$Python
)

$ErrorActionPreference = 'Stop'
# values piped into gh must leave PowerShell as UTF-8 (5.1 defaults to the OEM code page)
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

$VARIABLES = @('AZURE_SPEECH_REGION', 'ACTIONS_INCLUDED_MINUTES', 'ACTIONS_ALLOW_OVERAGE', 'IG_GRAPH_HOST', 'DASHBOARD_ACCOUNTS')
$missing = New-Object System.Collections.Generic.List[string]
$notes = New-Object System.Collections.Generic.List[string]

function Step($text) { Write-Host ""; Write-Host "== $text" -ForegroundColor Cyan }
function Ok($text) { Write-Host "   ok   $text" -ForegroundColor Green }
function Warn($text) { Write-Host "   --   $text" -ForegroundColor Yellow }
function Have($cmd) { return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

function VersionOf($cmd, $cmdArgs) {
  # native stderr must not become a terminating error under $ErrorActionPreference = 'Stop' (Windows PowerShell 5.1)
  $ErrorActionPreference = 'Continue'
  try { $out = & $cmd @cmdArgs 2>&1 | Out-String; return $out.Trim() } catch { return '' }
}

function Quiet($cmd, $cmdArgs, $stdin) {
  # runs a native command with its output hidden; returns its exit code
  $ErrorActionPreference = 'Continue'
  if ($null -ne $stdin) { $stdin | & $cmd @cmdArgs 2>&1 | Out-Null } else { & $cmd @cmdArgs 2>&1 | Out-Null }
  return $LASTEXITCODE
}

function VersionAtLeast($text, $major, $minor) {
  if ($text -match '(\d+)\.(\d+)') { return ([int]$Matches[1] -gt $major) -or ([int]$Matches[1] -eq $major -and [int]$Matches[2] -ge $minor) }
  return $false
}

# ---------------------------------------------------------------- 1. tools
Step 'Tools'

if (Have git) { Ok ("git " + (VersionOf git @('--version'))) } else { $missing.Add('git: https://git-scm.com/download/win') }

if (Have node) {
  $nv = VersionOf node @('--version')
  if (VersionAtLeast $nv 20 0) { Ok "node $nv" } else { $missing.Add("node 20+ (found $nv): https://nodejs.org") }
} else { $missing.Add('node 20+: https://nodejs.org (needed for the dashboard and the Meta AI browser)') }

if (Have ffmpeg) { Ok ((VersionOf ffmpeg @('-version')) -split "`n")[0] } else { $missing.Add('ffmpeg: winget install Gyan.FFmpeg (or https://ffmpeg.org/download.html), then reopen the terminal') }

if (Have gh) {
  Ok ((VersionOf gh @('--version')) -split "`n")[0]
  if ((Quiet gh @('auth', 'status')) -ne 0) { $notes.Add('gh is installed but not signed in: run `gh auth login` before using -Secrets') }
} else { $notes.Add('gh CLI not found (optional; only -Secrets needs it): winget install GitHub.cli') }

# python: pick an interpreter that is 3.11+
$py = $null; $pyArgs = @()
$candidates = @()
if ($Python) { $candidates += ,@($Python, @()) }
$candidates += ,@('py', @('-3.12')); $candidates += ,@('py', @('-3.11')); $candidates += ,@('py', @('-3')); $candidates += ,@('python', @()); $candidates += ,@('python3', @())
foreach ($c in $candidates) {
  $exe = $c[0]; $a = $c[1]
  if (-not (Have $exe)) { continue }
  $v = VersionOf $exe ($a + @('--version'))
  if ($v -match 'Python (\d+)\.(\d+)' -and (VersionAtLeast $v 3 11)) { $py = $exe; $pyArgs = $a; Ok "$v ($exe $a)"; break }
}
if (-not $py) { $missing.Add('Python 3.11+ : https://www.python.org/downloads/windows/ (tick "Add python.exe to PATH")') }

if ($missing.Count) {
  Write-Host ""
  Write-Host "Install these first, then run setup.ps1 again:" -ForegroundColor Red
  $missing | ForEach-Object { Write-Host "   - $_" }
  exit 1
}

# ---------------------------------------------------------------- 2. python venv + requirements
Step 'Python environment (.venv)'
$venvPy = Join-Path $root '.venv\Scripts\python.exe'
if (Test-Path $venvPy) { Ok '.venv exists' } else { & $py @pyArgs -m venv .venv; Ok 'created .venv' }
& $venvPy -m pip install --quiet --upgrade pip
$reqs = @('pipeline\requirements.txt', 'pipeline\folk\requirements.txt', 'pipeline\stick\requirements.txt', 'pipeline\mythology\requirements.txt', 'pipeline\metaai\requirements.txt')
$reqArgs = @(); foreach ($r in $reqs) { if (Test-Path $r) { $reqArgs += @('-r', $r) } }
& $venvPy -m pip install --quiet @reqArgs
Ok ('pipeline requirements: ' + (($reqs | Where-Object { Test-Path $_ }) -join ', '))
# the helpers the docs tell you to run on your PC (tokens, uploads, the NotebookLM CLI)
& $venvPy -m pip install --quiet 'notebooklm-py[headless,browser]' google-api-python-client google-auth google-auth-oauthlib pyyaml
Ok 'notebooklm-py, google-api-python-client, google-auth-oauthlib (token helpers)'

if ($MetaAI) {
  Step 'Meta AI browser stack (agent-browser + Chromium, Playwright Chromium)'
  & npm install -g --silent agent-browser@0.45.0
  & agent-browser install --with-deps
  & $venvPy -m pip install --quiet playwright
  & $venvPy -m playwright install chromium
  Ok 'agent-browser 0.45.0 + Playwright Chromium'
} else {
  $notes.Add('Meta AI stack not installed (add -MetaAI to run the fact / mythology pipelines or the Learn notes locally)')
}

# ---------------------------------------------------------------- 3. dashboard
if (-not $SkipDashboard) {
  Step 'Dashboard (npm install + .env.local)'
  Push-Location (Join-Path $root 'dashboard')
  try {
    if (Test-Path 'node_modules') { Ok 'node_modules exists (running npm install to sync)' }
    & npm install --no-audit --no-fund --loglevel=error
    Ok 'npm install'
    if (Test-Path '.env.local') { Ok '.env.local exists (left as it is)' }
    else {
      Copy-Item '.env.example' '.env.local'
      # a real signing secret instead of change-me
      $bytes = New-Object byte[] 32; [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
      $hex = ($bytes | ForEach-Object { $_.ToString('x2') }) -join ''
      $env1 = Get-Content '.env.local' -Raw
      $env1 = $env1 -replace '(?m)^AUTH_SECRET=.*$', "AUTH_SECRET=$hex"
      if ($Repo) { $env1 = $env1 -replace '(?m)^GITHUB_REPO=.*$', "GITHUB_REPO=$Repo" }
      [IO.File]::WriteAllText((Join-Path (Get-Location) '.env.local'), $env1, (New-Object System.Text.UTF8Encoding $false))
      Ok 'wrote .env.local from .env.example (AUTH_SECRET filled in)'
      $notes.Add('dashboard\.env.local: set GITHUB_TOKEN (fine-grained token: Actions read+write, Secrets / Variables / Contents / Issues / Metadata read) and DASHBOARD_USERS')
    }
  } finally { Pop-Location }
}

# ---------------------------------------------------------------- 4. secrets file -> GitHub
if ($Secrets) {
  Step "Repo secrets and variables from $Secrets"
  if (-not (Have gh)) { throw 'gh CLI is needed for -Secrets: winget install GitHub.cli, then gh auth login' }
  if ((Quiet gh @('auth', 'status')) -ne 0) { throw 'run `gh auth login` first' }
  if (-not (Test-Path $Secrets)) { throw "no such file: $Secrets" }
  if (-not $Repo) {
    $origin = (& git remote get-url origin 2>$null)
    if ($origin -match '[:/]([^/:]+/[^/]+?)(\.git)?$') { $Repo = $Matches[1] }
  }
  if (-not $Repo) { throw 'could not work out the repo; pass -Repo owner/name' }
  Write-Host "   repo $Repo"
  $set = 0; $skipped = 0
  foreach ($line in Get-Content $Secrets) {
    $t = $line.Trim()
    if (-not $t -or $t.StartsWith('#')) { continue }
    $eq = $t.IndexOf('=')
    if ($eq -lt 1) { Warn "skipped (no =): $t"; $skipped++; continue }
    $name = $t.Substring(0, $eq).Trim()
    $value = $t.Substring($eq + 1).Trim()
    if ($value.Length -ge 2 -and (($value[0] -eq '"' -and $value[-1] -eq '"') -or ($value[0] -eq "'" -and $value[-1] -eq "'"))) { $value = $value.Substring(1, $value.Length - 2) }
    if (-not $value) { Warn "skipped (empty): $name"; $skipped++; continue }
    if ($name -cnotmatch '^[A-Z][A-Z0-9_]*$') { Warn "skipped (not a secret name): $name"; $skipped++; continue }
    $kind = if ($VARIABLES -contains $name) { 'variable' } else { 'secret' }
    # the value goes in on stdin (gh strips the trailing newline), so quotes and JSON survive and nothing lands in a command line
    if ((Quiet gh @($kind, 'set', $name, '--repo', $Repo) $value) -eq 0) { Ok "$kind $name"; $set++ } else { Warn "failed: $kind $name"; $skipped++ }
  }
  Write-Host "   $set set, $skipped skipped"
  $notes.Add("delete $Secrets now that the values are on GitHub")
}

# ---------------------------------------------------------------- 5. next steps
Step 'Done'
Write-Host @"
   Run things locally
     .venv\Scripts\python.exe pipeline\notebooklm\yt_get_refresh_token.py --client-id ID --client-secret SECRET   # YouTube token per channel
     .venv\Scripts\notebooklm.exe login --master-token --account you@gmail.com                                      # NotebookLM token
     cd dashboard; npm run dev                                                                                       # dashboard on http://localhost:3000
   Repo secrets without this script: GitHub > Settings > Secrets and variables > Actions (every name is listed in
   dashboard\content\docs\overview.md, "All secrets and variables", and drawn on the dashboard's Wiring page).
"@
if ($notes.Count) { Write-Host "   To do:" -ForegroundColor Yellow; $notes | ForEach-Object { Write-Host "   - $_" } }
