# 等补合成完成 → 停顿整理 → 五项质检 → 重装数据 → 开训
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$ROOT = 'D:\Study\asr-finetune'
$py1 = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$py2 = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$dir = Join-Path $ROOT '02-tts\wav-index-fill'
$trim = Join-Path $ROOT '02-tts\wav-index-fill-trim'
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
Write-Output '=== 停顿整理 ==='
& $py1 (Join-Path $ROOT 'tools\pause-trim.py') $dir $trim 0.7 0.35 2>&1 | Select-Object -Last 1
Write-Output '=== 四项质检（trim 后） ==='
$qcText = & $py1 (Join-Path $ROOT 'tools\qc-indexfill.py') $trim 2>&1 | Select-Object -Last 1
Write-Output $qcText
$qc = $qcText | ConvertFrom-Json
$bad = @($qc.dur_fail_pct, $qc.silence_fail_pct, $qc.empty_fail_pct, $qc.clip_fail_pct) | Where-Object { $_ -gt 5 }
if ($qc.missing -gt 0 -or $qc.read_error -gt 0 -or $bad.Count -gt 0) { Write-Output 'QC-FAIL'; exit 2 }
Write-Output '=== 识别回检 100 条 ==='
& $py1 (Join-Path $ROOT 'tools\make-fill-sample.py') $trim | Out-Null
$cerText = & $py2 (Join-Path $ROOT 'tools\cer-parallel2.py') "C:\Users\Administrator\.dsh\speech-to-text\sensevoice\models\sensevoice-onnx\model.int8.onnx" "C:\Users\Administrator\.dsh\speech-to-text\sensevoice\models\sensevoice-onnx\tokens.txt" (Join-Path $ROOT 'tmp\fill-sample-pairs.jsonl') (Join-Path $ROOT 'tmp\fill-sample-cer.json') 4 0 1 2>&1 | Select-Object -Last 1
Write-Output $cerText
$cer = $cerText | ConvertFrom-Json
if ($cer.cer -gt 0.15) { Write-Output 'CER-FAIL'; exit 3 }
Write-Output '=== 重装数据 v5 ==='
& $py1 (Join-Path $ROOT 'tools\build-tier2-v5.py')
& $py1 (Join-Path $ROOT 'tools\build-sv-jsonl6.py')
Write-Output '=== 开训 sensevoice-11 ==='
& (Join-Path $ROOT 'tools\run-train-tier2d.ps1')
