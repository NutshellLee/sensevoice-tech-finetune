# 训练集合成分块：-Engine gpt|index -Chunk NN，输出 02-tts\wav-train2
param(
  [Parameter(Mandatory=$true)][string]$Engine,
  [Parameter(Mandatory=$true)][string]$Chunk
)
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
$ROOT = 'D:\Study\asr-finetune'
$LOG = Join-Path $ROOT 'tmp\logs'
New-Item -ItemType Directory -Force -Path $LOG | Out-Null
$logFile = Join-Path $LOG ("train2-{0}-{1}.log" -f $Engine, $Chunk)
if ($Engine -eq 'gpt') {
  $py = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
  $script = Join-Path $ROOT 'tools\tts_gptsovits.py'
  $out = Join-Path $ROOT '02-tts\wav-train2\gpt-sovits'
} else {
  $py = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
  $script = Join-Path $ROOT 'tools\tts_indextts.py'
  $out = Join-Path $ROOT '02-tts\wav-train2\index-tts'
}
$in = Join-Path $ROOT ("02-tts\split-train2\chunks\{0}-{1}.jsonl" -f $Engine, $Chunk)
$line = "[{0}] TRAIN CHUNK START {1}-{2}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Engine, $Chunk
Write-Output $line; Add-Content -LiteralPath $logFile -Value $line -Encoding utf8
& $py $script $in $out 2>&1 | ForEach-Object { Write-Output $_; Add-Content -LiteralPath $logFile -Value ([string]$_) -Encoding utf8 }
$end = "[{0}] TRAIN CHUNK END {1}-{2} exit={3}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Engine, $Chunk, $LASTEXITCODE
Write-Output $end; Add-Content -LiteralPath $logFile -Value $end -Encoding utf8
