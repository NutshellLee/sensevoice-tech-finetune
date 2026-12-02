# 等 sensevoice-11 训练结束 → 混合子集打分与候选平均 → 四候选三套全量
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
$ROOT = 'D:\Study\asr-finetune'
$run = Join-Path $ROOT '06-runs\sensevoice-11'
while ($true) {
  $procs = (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'train_ds' } | Measure-Object).Count
  $ck = (Get-ChildItem $run -Filter 'model.pt.ep*' -ErrorAction SilentlyContinue | Measure-Object).Count
  if ($procs -eq 0 -and $ck -ge 15) { break }
  Start-Sleep -Seconds 120
}
Write-Output '=== 训练结束，开始打分与选候选 ==='
& (Join-Path $ROOT 'tools\run-sv11.ps1')
Write-Output '=== 四候选三套全量 ==='
foreach ($tag in @('sv11-single','sv11-avg3','sv11-avg5','sv11-avg10')) {
  $stage = Join-Path $ROOT ("06-runs\._avg_" + $tag)
  if (-not (Test-Path (Join-Path $stage 'model.pt'))) { Write-Output "SKIP $tag"; continue }
  Write-Output "=== START $tag ==="
  & (Join-Path $ROOT 'tools\eval-candidate2.ps1') $stage $tag 6
}
Write-Output 'SV11-EVAL-DONE'
