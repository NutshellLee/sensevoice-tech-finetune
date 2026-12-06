$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\redo.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
$IDXPY='D:\Study\projects\index-tts\venv\Scripts\python.exe'
$PY310='D:\Python310\python.exe'
$env:PYTHONIOENCODING='utf-8'
Log 'redo tts start'
& $IDXPY (Join-Path $ROOT 'tools\tts_indextts.py') (Join-Path $ROOT 'tmp\redo-in.jsonl') (Join-Path $ROOT '02-tts\wav-redo') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('tts exit=' + $LASTEXITCODE)
Log 'trim'
& $PY310 (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-redo') (Join-Path $ROOT '02-tts\wav-redo-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'apply'
& $PY310 (Join-Path $ROOT 'tools\apply-spellfix.py') (Join-Path $ROOT 'tmp\redo-map.json') (Join-Path $ROOT '02-tts\wav-redo-trim') (Join-Path $ROOT 'tmp\redo-bak') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'qc'
& $IDXPY (Join-Path $ROOT 'tmp\qc-redo.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'redo done'
