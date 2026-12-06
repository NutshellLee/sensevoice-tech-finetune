$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\kwredo.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
$IDXPY='D:\Study\projects\index-tts\venv\Scripts\python.exe'
$PY310='D:\Python310\python.exe'
$env:PYTHONIOENCODING='utf-8'
Log 'kwredo start, waiting for final chain'
for($i=0;$i -lt 2880;$i++){
  $t = Get-Content (Join-Path $ROOT 'tmp\logs\final.log') -Tail 3 -ErrorAction SilentlyContinue
  if($t -match 'final chain done'){ break }
  Start-Sleep -Seconds 60
}
Log 'final chain done detected, start kw segmented redo'
& $IDXPY (Join-Path $ROOT 'tools\redo2.py') (Join-Path $ROOT 'tmp\kw-map.json') (Join-Path $ROOT '02-tts\wav-kw-seg') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('kw seg exit=' + $LASTEXITCODE)
Log 'kw2 segmented redo'
& $IDXPY (Join-Path $ROOT 'tools\redo2.py') (Join-Path $ROOT 'tmp\kw2-map.json') (Join-Path $ROOT '02-tts\wav-kw2-seg') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'kw trim'
& $PY310 (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-kw-seg') (Join-Path $ROOT '02-tts\wav-kw-seg-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'kw2 trim'
& $PY310 (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-kw2-seg') (Join-Path $ROOT '02-tts\wav-kw2-seg-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'kwredo done'
