$ErrorActionPreference = 'Stop'
$R   = 'D:\Study\asr-finetune'
$VPY = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$PY  = 'D:\Python310\python.exe'
$log = Join-Path $R 'tmp\stage2.log'
function Log($m) { $s = (Get-Date -Format 'HH:mm:ss') + ' ' + $m; Write-Host $s; Add-Content -LiteralPath $log -Value $s -Encoding UTF8 }

# 1) wait for the 8000 user-synth run to finish
$meta = Join-Path $R '02-tts\wav-tier4-user\indextts-meta.jsonl'
$deadline = (Get-Date).AddHours(20)
while ($true) {
    $n = 0
    if (Test-Path -LiteralPath $meta) { $n = @(Get-Content -LiteralPath $meta -Encoding UTF8 | Where-Object { $_.Trim() -ne '' }).Count }
    Log "user-synth meta=$n/8000"
    if ($n -ge 8000) { break }
    if ((Get-Date) -gt $deadline) { Log 'TIMEOUT waiting user synth'; exit 1 }
    Start-Sleep -Seconds 300
}
Log 'stage2 start'

# 2) resynth 559
Log 'tts 559 -> wav-tech3-fix'
& $VPY (Join-Path $R 'tools\tts_indextts.py') (Join-Path $R 'tmp\tech3-resynth-in.jsonl') (Join-Path $R '02-tts\wav-tech3-fix')
Log ('resynth exit ' + $LASTEXITCODE)

# 3) extra 117
Log 'tts 117 -> wav-tier4-extra'
& $VPY (Join-Path $R 'tools\tts_indextts.py') (Join-Path $R 'tmp\tier4-extra-in.jsonl') (Join-Path $R '02-tts\wav-tier4-extra')
Log ('extra exit ' + $LASTEXITCODE)

# 4) trim resynth
Log 'trim wav-tech3-fix'
& $PY (Join-Path $R 'tools\pause-trim.py') (Join-Path $R '02-tts\wav-tech3-fix') (Join-Path $R '02-tts\wav-tech3-fix-trim')
Log ('trim exit ' + $LASTEXITCODE)

# 5) backup and replace the 548 matching files
$trim = Join-Path $R '02-tts\wav-tech3-trim'
$bak  = Join-Path $R '02-tts\wav-tech3-trim-bak-before-resynth'
if (-not (Test-Path -LiteralPath $bak)) { Copy-Item -LiteralPath $trim -Destination $bak -Recurse; Log 'backup done' }
$copied = 0
Get-ChildItem -LiteralPath (Join-Path $R '02-tts\wav-tech3-fix-trim') -Filter *.wav | ForEach-Object {
    $dst = Join-Path $trim $_.Name
    if (Test-Path -LiteralPath $dst) { Copy-Item -LiteralPath $_.FullName -Destination $dst -Force; $copied++ }
}
Log ('replaced ' + $copied)

# 6) build table
Log 'build-tier4 --write'
& $PY (Join-Path $R 'tools\build-tier4.py') --write
Log ('build exit ' + $LASTEXITCODE)
Log 'stage2 done'
