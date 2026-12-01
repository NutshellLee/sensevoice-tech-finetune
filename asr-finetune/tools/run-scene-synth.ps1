# 场景集 1500 条正式合成：先用 GPT-SoVITS 跑 750 条，再用 indexTTS 跑 750 条。
# 两个引擎共用一张显卡，串行执行，避免显存打架。日志统一 UTF-8。
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$OutputEncoding = New-Object System.Text.UTF8Encoding $false

$ROOT = 'D:\Study\asr-finetune'
$LOG  = Join-Path $ROOT 'tmp\logs'
New-Item -ItemType Directory -Force -Path $LOG | Out-Null
$MAIN = Join-Path $LOG 'synth-main.log'

function Say([string]$m) {
  $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m
  Write-Output $line
  Add-Content -LiteralPath $MAIN -Value $line -Encoding utf8
}
function RunLogged([string]$py, [string]$script, [string]$in, [string]$out, [string]$logFile) {
  & $py $script $in $out 2>&1 | ForEach-Object {
    $line = [string]$_
    Write-Output $line
    Add-Content -LiteralPath $logFile -Value $line -Encoding utf8
  }
}

Say 'START gpt-sovits'
RunLogged 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe' (Join-Path $ROOT 'tools\tts_gptsovits.py') (Join-Path $ROOT '02-tts\split\gpt.jsonl') (Join-Path $ROOT '02-tts\wav\gpt-sovits') (Join-Path $LOG 'synth-gpt.log')
Say ("END gpt-sovits exit=$LASTEXITCODE")

Say 'START index-tts'
RunLogged 'D:\Study\projects\index-tts\venv\Scripts\python.exe' (Join-Path $ROOT 'tools\tts_indextts.py') (Join-Path $ROOT '02-tts\split\index.jsonl') (Join-Path $ROOT '02-tts\wav\index-tts') (Join-Path $LOG 'synth-index.log')
Say ("END index-tts exit=$LASTEXITCODE")

$n1 = (Get-ChildItem (Join-Path $ROOT '02-tts\wav\gpt-sovits') -Filter '*.wav' -ErrorAction SilentlyContinue).Count
$n2 = (Get-ChildItem (Join-Path $ROOT '02-tts\wav\index-tts') -Filter '*.wav' -ErrorAction SilentlyContinue).Count
Say ("DONE wav gpt=$n1 index=$n2")
