$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\cleanfix-watch.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
Log 'watch start'
$cf=Join-Path $ROOT 'tmp\logs\cleanfix.log'
for($i=0;$i -lt 400;$i++){
  $done=$false
  if(Test-Path $cf){ if((Get-Content $cf -Tail 3 -ErrorAction SilentlyContinue) -match 'cleanfix done'){ $done=$true } }
  if($done){ break }
  Start-Sleep -Seconds 60
}
Log 'cleanfix finished, run qc'
$PY='D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$env:PYTHONIOENCODING='utf-8'
& $PY (Join-Path $ROOT 'tmp\qc-cleanfix.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'qc done'
