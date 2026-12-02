# 等 sensevoice-12（纯真实数据诊断）训练结束，评 ep5 与 ep15 三套全量
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$ROOT = 'D:\Study\asr-finetune'
$py = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$run = Join-Path $ROOT '06-runs\sensevoice-12'
while ($true) {
  $procs = (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'train_ds' } | Measure-Object).Count
  $ck = (Get-ChildItem $run -Filter 'model.pt.ep*' -ErrorAction SilentlyContinue | Measure-Object).Count
  if ($procs -eq 0 -and $ck -ge 15) { break }
  Start-Sleep -Seconds 120
}
Write-Output '=== 训练结束，评估 ep5 与 ep15 ==='
foreach ($ep in @('5','15')) {
  $tag = 'sv12-ep' + $ep
  & $py (Join-Path $ROOT 'tools\avg-only.py') $run $ep $tag
  & (Join-Path $ROOT 'tools\eval-candidate2.ps1') (Join-Path $ROOT ("06-runs\._avg_" + $tag)) $tag 6
}
Write-Output 'SV12-EVAL-DONE'
