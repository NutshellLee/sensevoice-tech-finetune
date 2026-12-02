# 计划 7.2 全流程：混合子集打分 → 选候选 → 平均 → 三套全量
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$ROOT = 'D:\Study\asr-finetune'
$py1 = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$RUN = Join-Path $ROOT '06-runs\sensevoice-10'
$SCAN = Join-Path $ROOT 'tmp\scan-sv10-mixed.json'
Write-Output '=== 1 混合子集打分 ==='
& $py1 (Join-Path $ROOT 'tools\scan-mixed.py') $RUN $SCAN 2>&1 | Select-String '"ep"|BEST' | ForEach-Object { $_.Line }
Write-Output '=== 2 选候选 ==='
& $py1 (Join-Path $ROOT 'tools\pick-candidates.py') $SCAN (Join-Path $ROOT 'tmp\sv10-candidates.json') 2>&1 | Select-Object -Last 1
$c = Get-Content (Join-Path $ROOT 'tmp\sv10-candidates.json') -Raw -Encoding UTF8 | ConvertFrom-Json
Write-Output '=== 3 生成平均权重 ==='
& $py1 (Join-Path $ROOT 'tools\avg-only.py') $RUN ($c.single -join ',') sv10-single
& $py1 (Join-Path $ROOT 'tools\avg-only.py') $RUN ($c.avg3 -join ',') sv10-avg3
& $py1 (Join-Path $ROOT 'tools\avg-only.py') $RUN ($c.avg5 -join ',') sv10-avg5
& $py1 (Join-Path $ROOT 'tools\avg-only.py') $RUN ($c.avg10 -join ',') sv10-avg10
Write-Output 'SV10-CANDIDATES-READY'
