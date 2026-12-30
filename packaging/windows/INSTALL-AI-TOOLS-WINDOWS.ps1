#requires -Version 5.1
<#
  Installe UNIQUEMENT ce qui MANQUE pour MathSpace Studio sur Windows.
  Par défaut : SIMULATION (rien n'est installé). Ajouter -Apply pour installer.
  STATUT : NON TESTÉ sur Windows réel. Les identifiants winget sont à vérifier (winget search <nom>).
  Ne lit, ne stocke et ne demande aucune clé/jeton. Ne réinstalle pas ce qui fonctionne déjà.
  Exemples :  .\INSTALL-AI-TOOLS-WINDOWS.ps1                       (voir ce qui manque)
              .\INSTALL-AI-TOOLS-WINDOWS.ps1 -Apply                (installer le manquant)
              .\INSTALL-AI-TOOLS-WINDOWS.ps1 -Apply -WithOllama -Model qwen2.5:3b -WithPythonEnvs
  Après installation : ouvrir un NOUVEAU PowerShell (PATH), puis se connecter : claude  /  codex login  /  opencode auth login
#>
[CmdletBinding()]
param(
  [switch]$Apply, [switch]$WithOllama, [string]$Model = '', [switch]$WithPythonEnvs,
  [string]$Repo = (Join-Path $env:USERPROFILE 'MathSpace\mathspace-next')
)
$ErrorActionPreference = 'Continue'
function Have([string]$n) { [bool](Get-Command $n -ErrorAction SilentlyContinue) }
function Step([string]$name, [string]$cmd, [scriptblock]$install) {
  if (Have $cmd) { Write-Host ("[OK]      {0,-22} {1}" -f $name, (Get-Command $cmd | Select-Object -First 1).Source); return }
  if (-not $Apply) { Write-Host ("[MANQUE]  {0,-22} (relancer avec -Apply)" -f $name); return }
  Write-Host ("[INSTALL] {0}" -f $name) -ForegroundColor Cyan
  try { & $install } catch { Write-Warning "Échec: $name — $($_.Exception.Message)" }
}
if ($Apply -and -not (Have 'winget')) { Write-Warning "winget introuvable (Windows 10 1809+/11 requis) : installer « App Installer » depuis le Microsoft Store." }

Step 'Git'              'git'       { winget install --id Git.Git -e --source winget }
Step 'Python 3.12'      'python'    { winget install --id Python.Python.3.12 -e --source winget }
Step 'Node.js LTS'      'node'      { winget install --id OpenJS.NodeJS.LTS -e --source winget }
Step 'Claude Code CLI'  'claude'    { npm install -g '@anthropic-ai/claude-code' }
Step 'Codex CLI'        'codex'     { npm install -g '@openai/codex' }
Step 'OpenCode CLI'     'opencode'  { npm install -g opencode-ai }
Step 'ADB (platform-tools)' 'adb'   { winget install --id Google.PlatformTools -e --source winget }
Step 'Tesseract OCR'    'tesseract' { winget install --id UB-Mannheim.TesseractOCR -e --source winget }
if ($WithOllama -or $Model) {
  Step 'Ollama'         'ollama'    { winget install --id Ollama.Ollama -e --source winget }
  if ($Model -and $Apply -and (Have 'ollama')) { Write-Host "[PULL]    $Model" -ForegroundColor Cyan; ollama pull $Model }
}
if ($WithPythonEnvs) {
  # Environnements attendus par le Studio, créés dans le dossier PARENT du dépôt, seulement s'ils manquent.
  $base = Split-Path -Parent $Repo
  $py = (Get-Command python -ErrorAction SilentlyContinue)
  if (-not $py) { Write-Warning 'python introuvable : environnements ignorés.' }
  else {
    $envs = @{ 'venv-math-test' = @('sympy', 'numpy', 'pillow', 'opencv-python-headless', 'qrcode', 'playwright') }
    foreach ($k in $envs.Keys) {
      $dir = Join-Path $base $k
      if (Test-Path -LiteralPath (Join-Path $dir 'Scripts\python.exe')) { Write-Host "[OK]      $k déjà présent: $dir"; continue }
      if (-not $Apply) { Write-Host "[MANQUE]  $k (relancer avec -Apply)"; continue }
      Write-Host "[INSTALL] $k -> $dir" -ForegroundColor Cyan
      & $py.Source -m venv $dir; & (Join-Path $dir 'Scripts\python.exe') -m pip install --upgrade pip; & (Join-Path $dir 'Scripts\pip.exe') install @($envs[$k])
      Write-Host "          (navigateur de capture, optionnel :  $dir\Scripts\python.exe -m playwright install chromium)"
    }
    Write-Host "Docling / PaddleOCR (lourds) : non installés par ce script ; voir INSTALL-AI-TOOLS-AR.md."
  }
}
Write-Host "`nChatGPT : pas de CLI. Navigateur (lien de conversation dans le Studio) ou API : définir vous-même MATHSPACE_OPENAI_API_KEY et MATHSPACE_OPENAI_MODEL (clé API ≠ abonnement Plus). Ce script ne les touche pas."
