# 等补合成完成 → 重装数据 → 开训（sensevoice-11）
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
$ROOT = 'D:\Study\asr-finetune'
$py = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$dir = Join-Path $ROOT '02-tts\wav-index-fill'
$last = -1; $stable = 0; $n = 0
while ($true) {
  $n = (Get-ChildItem $dir -Filter *.wav -ErrorAction SilentlyContinue | Measure-Object).Count
  Write-Output ("[{0}] wav {1}/2102" -f (Get-Date -Format 'HH:mm:ss'), $n)
  if ($n -ge 2102) { break }
  if ($n -eq $last) { $stable++ } else { $stable = 0; $last = $n }
  if ($stable -ge 20) { Write-Output 'STALLED'; break }
  Start-Sleep -Seconds 60
}
if ($n -lt 2102) { Write-Output 'REBUILD-SKIPPED'; exit 1 }
Write-Output '=== 重装数据 v5 ==='
& $py (Join-Path $ROOT 'tools\build-tier2-v5.py')
& $py (Join-Path $ROOT 'tools\build-sv-jsonl6.py')
Write-Output '=== 开训 sensevoice-11 ==='
& (Join-Path $ROOT 'tools\run-train-tier2d.ps1')
