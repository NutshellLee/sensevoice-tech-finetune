param(
  [Parameter(Mandatory=$true)][string]$Model,
  [Parameter(Mandatory=$true)][string]$Tokens,
  [Parameter(Mandatory=$true)][string]$Pairs,
  [Parameter(Mandatory=$true)][string]$Out,
  [int]$Workers = 4
)
$ErrorActionPreference = 'Continue'
$ROOT = 'D:\Study\asr-finetune'
$py = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$tmp = Join-Path $ROOT 'tmp\shards'
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$lines = Get-Content $Pairs
$n = $lines.Count
$size = [math]::Ceiling($n / $Workers)
$procs = @()
$chunks = @()
for ($i = 0; $i -lt $Workers; $i++) {
  $start = $i * $size
  if ($start -ge $n) { break }
  $end = [math]::Min($start + $size - 1, $n - 1)
  $part = $lines[$start..$end]
  $pf = Join-Path $tmp ("pairs-{0}.jsonl" -f $i)
  [System.IO.File]::WriteAllLines($pf, $part, (New-Object System.Text.UTF8Encoding $false))
  $of = Join-Path $tmp ("shard-{0}.json" -f $i)
  $chunks += $of
  $p = Start-Process -FilePath $py -ArgumentList @("$ROOT\tools\cer-sherpa.py", $Model, $Tokens, $pf, $of, '0') -PassThru -NoNewWindow
  $procs += $p
}
foreach ($p in $procs) { $p.WaitForExit() }
& $py "$ROOT\tools\merge-eval.py" $Out @chunks
