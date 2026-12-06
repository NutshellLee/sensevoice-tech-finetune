$ErrorActionPreference = 'Continue'
$ROOT = 'D:\Study\asr-finetune'
$LOGDIR = Join-Path $ROOT 'tmp\logs'
New-Item -ItemType Directory -Force -Path $LOGDIR | Out-Null
$LOG = Join-Path $LOGDIR 'fix.log'
function Log($m) { $line = (Get-Date).ToString('HH:mm:ss') + ' ' + $m; Write-Output $line; Add-Content -LiteralPath $LOG -Value $line -Encoding utf8 }
$IDXPY = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$PY310 = 'D:\Python310\python.exe'
$env:PYTHONIOENCODING = 'utf-8'

Log 'step1 extras tts'
& $IDXPY (Join-Path $ROOT 'tools\tts_indextts.py') (Join-Path $ROOT 'tmp\tier4-extra-in.jsonl') (Join-Path $ROOT '02-tts\wav-tier4-extra') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('extras exit=' + $LASTEXITCODE)

Log 'step2 trim new extras'
$ex = Join-Path $ROOT '02-tts\wav-tier4-extra'
$tmpd = Join-Path $ROOT 'tmp\extra-new-trim'
if (Test-Path $tmpd) { Remove-Item $tmpd -Recurse -Force }
New-Item -ItemType Directory -Force -Path $tmpd | Out-Null
$srcd = Join-Path $ROOT 'tmp\extra-new-src'
if (Test-Path $srcd) { Remove-Item $srcd -Recurse -Force }
New-Item -ItemType Directory -Force -Path $srcd | Out-Null
foreach ($i in 146..155) { $f = Join-Path $ex ('t4x-0' + $i + '.wav'); if (Test-Path $f) { Copy-Item $f $srcd } }
& $PY310 (Join-Path $ROOT 'tools\pause-trim.py') $srcd $tmpd 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Get-ChildItem $tmpd -Filter *.wav | ForEach-Object { Copy-Item $_.FullName (Join-Path $ex $_.Name) -Force }
Log ('trim extras done ' + (Get-ChildItem $tmpd -Filter *.wav).Count)

Log 'step3 spellfix tts'
& $IDXPY (Join-Path $ROOT 'tools\tts_indextts.py') (Join-Path $ROOT 'tmp\spellfix-in.jsonl') (Join-Path $ROOT '02-tts\wav-spellfix') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('spellfix exit=' + $LASTEXITCODE)

Log 'step4 trim spellfix'
& $PY310 (Join-Path $ROOT 'tools\pause-trim.py') (Join-Path $ROOT '02-tts\wav-spellfix') (Join-Path $ROOT '02-tts\wav-spellfix-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('trim spellfix done ' + (Get-ChildItem (Join-Path $ROOT '02-tts\wav-spellfix-trim') -Filter *.wav -ErrorAction SilentlyContinue).Count)

Log 'step5 apply spellfix'
& $PY310 (Join-Path $ROOT 'tools\apply-spellfix.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }

Log 'step6 rebuild table'
& $PY310 (Join-Path $ROOT 'tools\build-tier4.py') --write 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('build exit=' + $LASTEXITCODE)

Log 'step7 train and post'
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $ROOT 'tools\run-tier4-finish.ps1')
Log 'ALL DONE'
