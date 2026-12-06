$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\chain.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
$PY='D:\Python310\python.exe'
$IDXPY='D:\Study\projects\index-tts\venv\Scripts\python.exe'
Set-Location $ROOT
Log 'chain start, waiting for redo2'
$deadline=(Get-Date).AddHours(30)
while((Get-Date) -lt $deadline){
  $done = Select-String -Path (Join-Path $ROOT 'tmp\logs\redo2.log') -Pattern 'ALL DONE' -Quiet
  if($done){ break }
  Start-Sleep -Seconds 60
}
$n=@(Get-ChildItem (Join-Path $ROOT '02-tts\wav-redo2') -Filter *.wav -ErrorAction SilentlyContinue).Count
Log ('redo2 count=' + $n)
if($n -lt 6119){ Log 'redo2 not finished in 30h, stop'; exit 1 }
Start-Sleep -Seconds 10
Log 'trim redo2'
& $PY (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-redo2') (Join-Path $ROOT '02-tts\wav-redo2-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'apply spellfix'
& $PY (Join-Path $ROOT 'tools\apply-spellfix.py') (Join-Path $ROOT 'tmp\redo-map.json') (Join-Path $ROOT '02-tts\wav-redo2-trim') (Join-Path $ROOT 'tmp\redo2-bak') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'kw synth'
& $IDXPY (Join-Path $ROOT 'tools\redo2.py') (Join-Path $ROOT 'tmp\kw-map2.json') (Join-Path $ROOT '02-tts\wav-kw-seg') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'kw trim'
& $PY (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-kw-seg') (Join-Path $ROOT '02-tts\wav-kw-seg-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'kw2 synth'
& $IDXPY (Join-Path $ROOT 'tools\redo2.py') (Join-Path $ROOT 'tmp\kw2-map2.json') (Join-Path $ROOT '02-tts\wav-kw2-seg') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'kw2 trim'
& $PY (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-kw2-seg') (Join-Path $ROOT '02-tts\wav-kw2-seg-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log 'chain done'
