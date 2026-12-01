$ErrorActionPreference = 'Continue'
$URL = 'https://www.openslr.org/resources/33/data_aishell.tgz'
$TOTAL = [int64]15582913665
$N = 8
$DIR = 'D:\Study\datasets\aishell'
$CHUNK = [int64][math]::Ceiling($TOTAL / $N)
Get-Process curl -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
$jobs = @()
for ($i = 0; $i -lt $N; $i++) {
  $start = [int64]($i * $CHUNK)
  $end = [int64][math]::Min($TOTAL - 1, $start + $CHUNK - 1)
  $need = $end - $start + 1
  $seg = Join-Path $DIR ("seg{0:D2}.bin" -f $i)
  $jobs += Start-Job -ScriptBlock {
    param($URL, $seg, $start, $end, $need)
    if (-not (Test-Path $seg)) { New-Item -ItemType File -Path $seg | Out-Null }
    $guard = 0
    while (((Get-Item $seg).Length -lt $need) -and ($guard -lt 30)) {
      $guard++
      $have = (Get-Item $seg).Length
      $from = $start + $have
      $tmp = "$seg.tmp"
      curl.exe -s -L --max-time 1800 --retry 3 -r "$from-$end" -o $tmp $URL
      if ((Test-Path $tmp) -and ((Get-Item $tmp).Length -gt 0)) {
        $fs = [System.IO.File]::Open($seg, [System.IO.FileMode]::Append)
        $ts = [System.IO.File]::OpenRead($tmp)
        $ts.CopyTo($fs); $fs.Close(); $ts.Close()
      }
      if (Test-Path $tmp) { Remove-Item $tmp -Force }
    }
  } -ArgumentList $URL, $seg, $start, $end, $need
}
$jobs | Wait-Job | Out-Null
$jobs | Remove-Job -Force
$out = Join-Path $DIR 'data_aishell.tgz'
if (Test-Path $out) { Remove-Item $out -Force }
$ofs = [System.IO.File]::Create($out)
for ($i = 0; $i -lt $N; $i++) {
  $seg = Join-Path $DIR ("seg{0:D2}.bin" -f $i)
  $ifs = [System.IO.File]::OpenRead($seg); $ifs.CopyTo($ofs); $ifs.Close()
}
$ofs.Close()
Write-Output ("merged size=" + (Get-Item $out).Length)
for ($i = 0; $i -lt $N; $i++) { Remove-Item (Join-Path $DIR ("seg{0:D2}.bin" -f $i)) -Force }
Write-Output 'DOWNLOAD_DONE'
