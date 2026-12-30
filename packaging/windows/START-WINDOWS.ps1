#requires -Version 5.1
<#
  MathSpace Command Center — démarrage unique (PowerShell 5.1+).
  STATUT : NON TESTÉ sur Windows réel (aucun Windows disponible pendant la rédaction) — voir TESTS.md, T01.
  Ne supprime rien, ne réinstalle rien. Détecte : fichier absent, plusieurs versions, Python < 3.11,
  dépôt incomplet, port occupé. Affiche le script, le dépôt, le dossier des sessions et l'URL.
  Exemples :  .\START-WINDOWS.ps1
              .\START-WINDOWS.ps1 -Repo 'C:\Users\Admin\MathSpace\mathspace-next' -Port 8768 -NoBrowser
#>
[CmdletBinding()]
param(
  [string]$Repo = (Join-Path $env:USERPROFILE 'MathSpace\mathspace-next'),
  [int]$Port = 8767,
  [switch]$NoBrowser
)
$ErrorActionPreference = 'Stop'
function Fail([string]$m) { Write-Host "ERREUR: $m" -ForegroundColor Red; exit 1 }

# 1. Script : toujours résolu depuis le dossier de CE fichier (pas du dossier courant).
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$found = @(Get-ChildItem -LiteralPath $here -Filter 'MathSpace-AI-Command-Center-V*.py' -File -ErrorAction SilentlyContinue |
  Sort-Object -Property @{Expression = { if ($_.Name -match 'V(\d+)') { [int]$Matches[1] } else { 0 } }; Descending = $true }, @{Expression = 'Name'; Descending = $true })
if ($found.Count -eq 0) { Fail "Aucun MathSpace-AI-Command-Center-V*.py dans : $here" }
$script = $found[0].FullName
if ($found.Count -gt 1) {
  Write-Warning ("Plusieurs versions présentes ; utilisation de {0}. Autres : {1}" -f $found[0].Name, (($found | Select-Object -Skip 1 | ForEach-Object { $_.Name }) -join ', '))
}

# 2. Python 3.11+
$py = $null; $pyArgs = @()
foreach ($c in 'python', 'python3') {
  $cmd = Get-Command $c -ErrorAction SilentlyContinue
  if ($cmd -and $cmd.Source -notmatch 'WindowsApps') { $py = $cmd.Source; break }
}
if (-not $py) { $l = Get-Command py -ErrorAction SilentlyContinue; if ($l) { $py = $l.Source; $pyArgs = @('-3') } }
if (-not $py) { Fail 'Python 3.11+ introuvable (ni python, ni py -3).' }
$ver = (& $py @pyArgs -c "import sys;print('%d.%d' % sys.version_info[:2])").Trim()
if ([version]$ver -lt [version]'3.11') { Fail "Python $ver trouvé ; 3.11 ou plus requis." }

# 3. Dépôt
if (-not (Test-Path -LiteralPath $Repo -PathType Container)) { Fail "Dépôt introuvable : $Repo  (utiliser -Repo)" }
$Repo = (Resolve-Path -LiteralPath $Repo).Path
if (-not (Test-Path -LiteralPath (Join-Path $Repo 'index.html'))) { Fail "index.html absent dans : $Repo" }
if (-not (Test-Path -LiteralPath (Join-Path $Repo 'docs\mathspace-control\tasks') -PathType Container)) { Fail "docs\mathspace-control\tasks absent dans : $Repo" }

# 4. Port
try { $l = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $Port); $l.Start(); $l.Stop() }
catch { Fail "Port $Port occupé (un autre Studio ?). Fermer l'autre fenêtre ou utiliser -Port 8768." }

$sessions = Join-Path (Split-Path -Parent $Repo) 'Command-Center-Sessions'
Write-Host "Script   : $script"
Write-Host "Python   : $py $ver"
Write-Host "Dépôt    : $Repo"
Write-Host "Sessions : $sessions  (conservées ; jamais supprimées)"
Write-Host "URL      : http://127.0.0.1:$Port/`n"

$env:PYTHONUTF8 = '1'
$argList = @($pyArgs) + @($script, '--repo', $Repo, '--port', "$Port")
if ($NoBrowser) { $argList += '--no-browser' }
& $py @argList
exit $LASTEXITCODE
