$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\rebuild-clean.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
Log 'wait qc'
for($i=0;$i -lt 400;$i++){
  if(Test-Path (Join-Path $ROOT 'tmp\qc-cleanfix.json')){ break }
  Start-Sleep -Seconds 60
}
Log 'rebuild clean table'
$PY='D:\Python310\python.exe'
$env:PYTHONIOENCODING='utf-8'
& $PY (Join-Path $ROOT 'tmp\rebuild-clean.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'rebuild done'
