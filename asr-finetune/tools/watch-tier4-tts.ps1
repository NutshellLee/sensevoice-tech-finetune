# 第4档 8000 条用户用词合成看护：进程死了自动续跑（meta 续跑），8000 条齐了退出
$ErrorActionPreference = 'Continue'
$py     = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$script = 'D:\Study\asr-finetune\tools\tts_indextts.py'
$in     = 'D:\Study\asr-finetune\02-tts\tier4-user-in.jsonl'
$out    = 'D:\Study\asr-finetune\02-tts\wav-tier4-user'
$meta   = Join-Path $out 'indextts-meta.jsonl'
$log    = 'D:\Study\asr-finetune\tmp\watch-tier4-tts.log'
$so     = 'D:\Study\asr-finetune\tmp\tts-tier4-user.out.log'
$se     = 'D:\Study\asr-finetune\tmp\tts-tier4-user.err.log'

function Get-Done {
  if (-not (Test-Path $meta)) { return 0 }
  return (Get-Content -LiteralPath $meta -Encoding UTF8 | Where-Object { $_.Trim() -ne '' }).Count
}
function Add-Log($msg) {
  Add-Content -LiteralPath $log -Value ((Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + ' ' + $msg) -Encoding UTF8
}

Add-Log ('WATCH START pid=' + $PID)
while ($true) {
  $done = Get-Done
  if ($done -ge 8000) { Add-Log ('COMPLETE done=' + $done); break }
  $running = @(Get-CimInstance Win32_Process -Filter "Name like '%python%'" | Where-Object { $_.CommandLine -like '*tts_indextts.py*tier4-user*' })
  if ($running.Count -eq 0) {
    Add-Log ('RESTART at done=' + $done)
    Start-Process -FilePath $py -ArgumentList @($script, $in, $out) -WorkingDirectory 'D:\Study\projects\index-tts' -WindowStyle Hidden -RedirectStandardOutput $so -RedirectStandardError $se
    Start-Sleep -Seconds 180
  } else {
    Add-Log ('alive done=' + $done + ' proc=' + ($running[0].ProcessId))
    Start-Sleep -Seconds 300
  }
}
