$ErrorActionPreference = 'Continue'
$ROOT = 'D:\Study\asr-finetune'
$LOGDIR = Join-Path $ROOT 'tmp\logs'
New-Item -ItemType Directory -Force -Path $LOGDIR | Out-Null
$LOG = Join-Path $LOGDIR 'finish-clean.log'
function Log($m) { $line = (Get-Date).ToString('HH:mm:ss') + ' ' + $m; Write-Output $line; Add-Content -LiteralPath $LOG -Value $line -Encoding utf8 }
Log 'finish-clean start'
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $ROOT 'tools\run-train-tier4-clean.ps1')
Log ('train exit=' + $LASTEXITCODE)
$py = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
Set-Location $ROOT
& $py (Join-Path $ROOT 'tools\post-tier4.py') 2>&1 | ForEach-Object { Write-Output $_; Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('post exit=' + $LASTEXITCODE)
Log 'finish-clean done'
