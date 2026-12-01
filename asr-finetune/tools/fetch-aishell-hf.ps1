$ErrorActionPreference = 'Continue'
$DIR = 'D:\Study\datasets\aishell'
$BASE = 'https://hf-mirror.com/datasets/AISHELL/AISHELL-1/resolve/main/'
New-Item -ItemType Directory -Force -Path "$DIR\wav" | Out-Null
curl.exe -sL --retry 3 -o "$DIR\aishell_transcript_v0.8.txt" ($BASE + 'data_aishell/transcript/aishell_transcript_v0.8.txt')
$speakers = @('S0002','S0003','S0004','S0005','S0006','S0007','S0008','S0009','S0010','S0011')
foreach ($s in $speakers) {
  $tgz = "$DIR\wav\$s.tar.gz"
  if (-not (Test-Path $tgz) -or (Get-Item $tgz).Length -lt 1000000) {
    curl.exe -sL --retry 3 -o $tgz ($BASE + "data_aishell/wav/$s.tar.gz")
  }
  Write-Output ("got " + $s + " " + [math]::Round((Get-Item $tgz).Length/1MB,1) + " MB")
}
foreach ($s in $speakers) {
  tar.exe -xzf "$DIR\wav\$s.tar.gz" -C "$DIR\wav"
}
Get-ChildItem "$DIR\wav" -Directory | Select-Object -First 12 Name | Format-Table -AutoSize | Out-String -Width 40
Write-Output ("wav count=" + (Get-ChildItem "$DIR\wav" -Recurse -Filter '*.wav' | Measure-Object).Count)
