$ErrorActionPreference = 'Continue'
$R   = 'D:\Study\asr-finetune'
$log = Join-Path $R 'tmp\stage4.log'
function Log($m) { $s = (Get-Date -Format 'HH:mm:ss') + ' ' + $m; Write-Host $s; Add-Content -LiteralPath $log -Value $s -Encoding UTF8 }
$ep15 = Join-Path $R '06-runs\sensevoice-tier4\model.pt.ep15'
$deadline = (Get-Date).AddHours(30)
while ($true) {
    if (Test-Path -LiteralPath $ep15) {
        $age = ((Get-Date) - (Get-Item -LiteralPath $ep15).LastWriteTime).TotalSeconds
        if ($age -gt 120) { Log ('ep15 settled, age=' + [int]$age); break }
    }
    if ((Get-Date) -gt $deadline) { Log 'TIMEOUT waiting ep15'; exit 1 }
    Start-Sleep -Seconds 300
}
Log 'start post-tier4'
& 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe' -X utf8 (Join-Path $R 'tools\post-tier4.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath (Join-Path $R 'tmp\logs\post-tier4.log') -Value ([string]$_) -Encoding utf8 }
Log ('post exit ' + $LASTEXITCODE)
