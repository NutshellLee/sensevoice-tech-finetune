$ErrorActionPreference = 'Continue'
$R   = 'D:\Study\asr-finetune'
$log = Join-Path $R 'tmp\stage3.log'
function Log($m) { $s = (Get-Date -Format 'HH:mm:ss') + ' ' + $m; Write-Host $s; Add-Content -LiteralPath $log -Value $s -Encoding UTF8 }

$train = Join-Path $R '04-train-data\train_sv_t4.jsonl'
$report = Join-Path $R 'tmp\tier4-build-report.json'
$deadline = (Get-Date).AddHours(24)
while ($true) {
    if ((Test-Path -LiteralPath $train) -and (Test-Path -LiteralPath $report)) {
        $n = @(Get-Content -LiteralPath $train -Encoding UTF8 | Where-Object { $_.Trim() -ne '' }).Count
        $j = Get-Content -LiteralPath $report -Raw -Encoding UTF8 | ConvertFrom-Json
        Log ('train rows=' + $n + ' report_total=' + $j.total + ' dup_key=' + $j.dup_key + ' punct=' + $j.target_has_punct + ' upper=' + $j.target_has_upper)
        if ($n -ge 26000 -and $j.dup_key -eq 0 -and $j.target_has_punct -eq 0 -and $j.target_has_upper -eq 0) { break }
        Log 'GATE FAIL, stop without training'
        exit 1
    }
    if ((Get-Date) -gt $deadline) { Log 'TIMEOUT waiting tier4 table'; exit 1 }
    Start-Sleep -Seconds 300
}
Log 'gate passed, start training'
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $R 'tools\run-train-tier4.ps1')
Log ('training exit ' + $LASTEXITCODE)
Log 'stage3 done'
