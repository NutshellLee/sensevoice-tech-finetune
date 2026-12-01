param(
  [Parameter(Mandatory=$true)][string]$Engine,
  [Parameter(Mandatory=$true)][int]$From,
  [Parameter(Mandatory=$true)][int]$To
)
$ErrorActionPreference = 'Continue'
$ROOT = 'D:\Study\asr-finetune'
for ($c = $From; $c -le $To; $c++) {
  $nn = '{0:D2}' -f $c
  & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$ROOT\tools\run-chunk-train2.ps1" -Engine $Engine -Chunk $nn
  $log = "$ROOT\tmp\logs\train2-$Engine-$nn.log"
  $err = 0
  if (Test-Path $log) { $err = (Select-String -Path $log -Pattern '^ERR' -ErrorAction SilentlyContinue | Measure-Object).Count }
  if ($Engine -eq 'gpt') { $dir = "$ROOT\02-tts\wav-train2\gpt-sovits" } else { $dir = "$ROOT\02-tts\wav-train2\index-tts" }
  $wav = (Get-ChildItem $dir -Filter '*.wav' -ErrorAction SilentlyContinue).Count
  $status = 'completed'
  if ($err -gt 0) { $status = 'failed' }
  Add-Content -LiteralPath "$ROOT\tmp\jobs-ledger.jsonl" -Value ('{"id":"train2-synth-' + $Engine + '-' + $nn + '","wav":' + $wav + ',"err":' + $err + ',"status":"' + $status + '"}') -Encoding utf8
  Write-Output ("chunk " + $Engine + "-" + $nn + " wav=" + $wav + " err=" + $err)
  if ($err -gt 0) { Write-Output 'STOP on error'; break }
}
