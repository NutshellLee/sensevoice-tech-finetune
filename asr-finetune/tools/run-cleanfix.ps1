$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\cleanfix.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
$IDXPY='D:\Study\projects\index-tts\venv\Scripts\python.exe'
$PY310='D:\Python310\python.exe'
$env:PYTHONIOENCODING='utf-8'
Log 'cleanfix tts start'
& $IDXPY (Join-Path $ROOT 'tools\tts_indextts.py') (Join-Path $ROOT 'tmp\cleanfix-in.jsonl') (Join-Path $ROOT '02-tts\wav-cleanfix') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('tts exit=' + $LASTEXITCODE)
Log 'trim'
& $PY310 (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-cleanfix') (Join-Path $ROOT '02-tts\wav-cleanfix-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'apply'
& $PY310 (Join-Path $ROOT 'tools\apply-spellfix.py') (Join-Path $ROOT 'tmp\cleanfix-map.json') (Join-Path $ROOT '02-tts\wav-cleanfix-trim') (Join-Path $ROOT 'tmp\cleanfix-bak') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'cleanfix done'
