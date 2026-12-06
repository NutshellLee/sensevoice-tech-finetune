$ErrorActionPreference='Continue'
$ROOT='D:\Study\asr-finetune'
$LOG=Join-Path $ROOT 'tmp\logs\verdict.log'
function Log($m){ $l=(Get-Date).ToString('HH:mm:ss')+' '+$m; Write-Output $l; Add-Content -LiteralPath $LOG -Value $l -Encoding utf8 }
$PY='D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
Set-Location $ROOT
Log 'verdict watch start'
$deadline=(Get-Date).AddHours(40)
while((Get-Date) -lt $deadline){
  $s2=Join-Path $ROOT 'tmp\logs\stage2.log'
  if(Test-Path $s2){
    $done = Select-String -Path $s2 -Pattern 'stage2 done' -Quiet
    if($done){ break }
  }
  Start-Sleep -Seconds 120
}
if(-not $done){ Log 'stage2 not done in 40h, stop'; exit 1 }
Log 'stage2 done, write verdict'
& $PY (Join-Path $ROOT 'tools\write-tier4-verdict.py') 2>&1 | ForEach-Object { Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
Log ('verdict exit=' + $LASTEXITCODE)
Log 'verdict done'
