$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\stage2.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
$PY='D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
Set-Location $ROOT
Log 'stage2 start, waiting chain'
$deadline=(Get-Date).AddHours(30)
while((Get-Date) -lt $deadline){
  $done = Select-String -Path (Join-Path $ROOT 'tmp\logs\chain.log') -Pattern 'chain done' -Quiet
  if($done){ break }
  Start-Sleep -Seconds 60
}
if(-not $done){ Log 'chain not done in 30h, stop'; exit 1 }
Log 'chain done, build table'
& $PY (Join-Path $ROOT 'tmp\build-final-table.py') '--write' 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
$final = Join-Path $ROOT '04-train-data\train_sv_t4_final.jsonl'
if(-not (Test-Path $final)){ Log 'final table missing, stop'; exit 1 }
Log 'start training'
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $ROOT 'tools\run-train-tier4-final.ps1') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('train exit=' + $LASTEXITCODE)
Log 'start eval'
& $PY (Join-Path $ROOT 'tools\post-tier4.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('eval exit=' + $LASTEXITCODE)
Log 'stage2 done'
