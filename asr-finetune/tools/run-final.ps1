$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\final.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
$IDXPY='D:\Study\projects\index-tts\venv\Scripts\python.exe'
$PY310='D:\Python310\python.exe'
$env:PYTHONIOENCODING='utf-8'
Log 'final chain start'
# 1) 等关键词补充句合成完
for($i=0;$i -lt 300;$i++){
  $n=@(Get-ChildItem (Join-Path $ROOT '02-tts\wav-kw') -Filter *.wav -ErrorAction SilentlyContinue).Count
  if($n -ge 375){ break }
  Start-Sleep -Seconds 60
}
Log 'kw tts done'
Start-Sleep -Seconds 10
Log 'kw trim'
& $PY310 (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-kw') (Join-Path $ROOT '02-tts\wav-kw-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'redo2 start'
& $IDXPY (Join-Path $ROOT 'tools\redo2.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('redo2 exit=' + $LASTEXITCODE)
Log 'redo2 trim'
& $PY310 (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-redo2') (Join-Path $ROOT '02-tts\wav-redo2-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'redo2 apply'
& $PY310 (Join-Path $ROOT 'tools\apply-spellfix.py') (Join-Path $ROOT 'tmp\redo-map.json') (Join-Path $ROOT '02-tts\wav-redo2-trim') (Join-Path $ROOT 'tmp\redo2-bak') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'final chain done'
