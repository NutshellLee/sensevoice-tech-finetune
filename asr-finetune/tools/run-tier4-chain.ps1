$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
$R  = 'D:\Study\asr-finetune'
$PY = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$TT = 'D:\Study\asr-finetune\tools\tts_indextts.py'
$log = Join-Path $R 'tmp\chain.log'
function Log($m) { $s = (Get-Date -Format 'HH:mm:ss') + ' ' + $m; Write-Output $s; Add-Content -LiteralPath $log -Value $s -Encoding UTF8 }
function MetaCount($dir) { $p = Join-Path $dir 'indextts-meta.jsonl'; if (-not (Test-Path $p)) { return 0 }; return @(Get-Content -LiteralPath $p -Encoding UTF8 | Where-Object { $_.Trim() -ne '' }).Count }
function CleanOrphans($dir, $in) {
    $meta = Join-Path $dir 'indextts-meta.jsonl'
    $done = @{}
    if (Test-Path $meta) { Get-Content -LiteralPath $meta -Encoding UTF8 | ForEach-Object { try { $done[(ConvertFrom-Json $_).id] = 1 } catch {} } }
    $ids = @{}
    Get-Content -LiteralPath $in -Encoding UTF8 | ForEach-Object { if ($_.Trim()) { try { $ids[(ConvertFrom-Json $_).id] = 1 } catch {} } }
    if (Test-Path $dir) {
        Get-ChildItem $dir -Filter '*.wav' | ForEach-Object {
            $id = $_.BaseName
            if ($ids.ContainsKey($id) -and -not $done.ContainsKey($id)) { Remove-Item $_.FullName -Force; Log ('orphan removed ' + $id) }
        }
    }
}
function RunTTS($in, $dir, $want, $label) {
    CleanOrphans $dir $in
    for ($try = 1; $try -le 3; $try++) {
        Log ($label + ' run try=' + $try + ' have=' + (MetaCount $dir))
        & $PY $TT $in $dir 2>&1 | ForEach-Object { Add-Content -LiteralPath (Join-Path $R ('tmp\' + $label + '.out.log')) -Value ([string]$_) -Encoding UTF8 }
        $n = MetaCount $dir
        Log ($label + ' done=' + $n + '/' + $want)
        if ($n -ge $want) { return $true }
        Start-Sleep -Seconds 60
    }
    Log ($label + ' INCOMPLETE need=' + $want + ' got=' + (MetaCount $dir))
    return $false
}

Log 'CHAIN START'
if (-not (RunTTS (Join-Path $R '02-tts\tier4-user-in.jsonl') (Join-Path $R '02-tts\wav-tier4-user') 8000 'tts-user')) { Log 'ABORT at tts-user'; exit 1 }
if (-not (RunTTS (Join-Path $R 'tmp\tech3-resynth-in.jsonl') (Join-Path $R '02-tts\wav-tech3-fix') 559 'tts-resynth')) { Log 'ABORT at resynth'; exit 1 }
if (-not (RunTTS (Join-Path $R 'tmp\tier4-extra-in.jsonl') (Join-Path $R '02-tts\wav-tier4-extra') 117 'tts-extra')) { Log 'ABORT at extra'; exit 1 }

Log 'trim start'
& $PY (Join-Path $R 'tools\pause-trim.py') (Join-Path $R '02-tts\wav-tech3-fix') (Join-Path $R '02-tts\wav-tech3-fix-trim') 2>&1 | ForEach-Object { Add-Content -LiteralPath (Join-Path $R 'tmp\trim.out.log') -Value ([string]$_) -Encoding UTF8 }
Log ('trim done exit=' + $LASTEXITCODE + ' files=' + @(Get-ChildItem (Join-Path $R '02-tts\wav-tech3-fix-trim') -Filter *.wav -ErrorAction SilentlyContinue).Count)

$bak = Join-Path $R '02-tts\wav-tech3-trim-bak-before-resynth'
if (-not (Test-Path $bak)) { Copy-Item -LiteralPath (Join-Path $R '02-tts\wav-tech3-trim') -Destination $bak -Recurse -Force; Log ('backup made ' + $bak) }
else { Log 'backup already exists' }
$src = Join-Path $R '02-tts\wav-tech3-fix-trim'
$dst = Join-Path $R '02-tts\wav-tech3-trim'
$n = 0
Get-ChildItem $src -Filter '*.wav' | ForEach-Object { $t = Join-Path $dst $_.Name; Copy-Item -LiteralPath $_.FullName -Destination $t -Force; $n++ }
Log ('replaced ' + $n + ' wavs')

Log 'build table'
& 'D:\Python310\python.exe' -X utf8 (Join-Path $R 'tools\build-tier4.py') --write 2>&1 | ForEach-Object { Log $_ }
Log ('build exit=' + $LASTEXITCODE)

$trainPath = Join-Path $R '04-train-data\train_sv_t4.jsonl'
$repPath   = Join-Path $R 'tmp\tier4-build-report.json'
$gateOk = $false
if ((Test-Path $trainPath) -and (Test-Path $repPath)) {
    $rows = @(Get-Content -LiteralPath $trainPath -Encoding UTF8 | Where-Object { $_.Trim() -ne '' }).Count
    $j = Get-Content -LiteralPath $repPath -Raw -Encoding UTF8 | ConvertFrom-Json
    Log ('gate rows=' + $rows + ' total=' + $j.total + ' dup=' + $j.dup_key + ' punct=' + $j.target_has_punct + ' upper=' + $j.target_has_upper)
    if ($rows -ge 26000 -and $j.dup_key -eq 0 -and $j.target_has_punct -eq 0 -and $j.target_has_upper -eq 0) { $gateOk = $true }
}
if ($gateOk) {
    Log 'train start'
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $R 'tools\run-train-tier4.ps1') 2>&1 | ForEach-Object { Add-Content -LiteralPath (Join-Path $R 'tmp\chain-train.out.log') -Value ([string]$_) -Encoding UTF8 }
    Log ('train exit=' + $LASTEXITCODE)
    Log 'post start'
    & 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe' -X utf8 (Join-Path $R 'tools\post-tier4.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath (Join-Path $R 'tmp\chain-post.out.log') -Value ([string]$_) -Encoding UTF8 }
    Log ('post exit=' + $LASTEXITCODE)
}
Log 'CHAIN DONE'
