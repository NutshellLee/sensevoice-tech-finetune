$DIR = 'D:\Study\datasets\aishell'
$BASE = 'https://hf-mirror.com/datasets/AISHELL/AISHELL-1/resolve/main/'
$speakers = @('S0012','S0013','S0014','S0015','S0016','S0017','S0018','S0019','S0020','S0021','S0022','S0023')
foreach ($s in $speakers) {
  $tgz = "$DIR\wav\$s.tar.gz"
  if (-not (Test-Path $tgz) -or (Get-Item $tgz).Length -lt 1000000) { curl.exe -sL --retry 3 -o $tgz ($BASE + "data_aishell/wav/$s.tar.gz") }
  tar.exe -xzf $tgz -C "$DIR\wav"
  Write-Output ("got $s")
}
Write-Output ("wav count=" + (Get-ChildItem "$DIR\wav" -Recurse -Filter '*.wav' | Measure-Object).Count)