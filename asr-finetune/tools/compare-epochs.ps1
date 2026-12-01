$ErrorActionPreference = 'Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:PYTHONIOENCODING = 'utf-8'
$ROOT = 'D:\Study\asr-finetune'
$py1 = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$py2 = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$cache = 'C:\Users\Administrator\.cache\modelscope\models\iic--SenseVoiceSmall\snapshots\master'
$pairs = "$ROOT\tmp\aishell-pairs-1000.jsonl"
$epochs = @(13, 15)
foreach ($e in $epochs) {
  $src = "$ROOT\06-runs\sensevoice-7"
  $dst = "$ROOT\06-runs\sensevoice-7-ep$e"
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  Copy-Item "$src\config.yaml" $dst -Force
  Copy-Item "$cache\tokens.json" $dst -Force
  Copy-Item "$cache\chn_jpn_yue_eng_ko_spectok.bpe.model" $dst -Force
  Copy-Item "$cache\am.mvn" $dst -Force
  Copy-Item "$src\model.pt.ep$e" "$dst\model.pt" -Force
  (Get-Content "$dst\config.yaml") -replace 'output_dir: .*', "output_dir: $dst" | Set-Content "$dst\config.yaml" -Encoding utf8
  & $py1 "$ROOT\tools\export-onnx.py" $dst 2>&1 | Select-String -Pattern 'EXPORTED' | ForEach-Object { $_.Line }
  & $py1 "$ROOT\tools\convert-sherpa.py" $dst "$dst-sherpa" 2>&1 | Select-String -Pattern '"int8"' | ForEach-Object { $_.Line }
  & $py2 "$ROOT\tools\cer-sherpa.py" "$dst-sherpa\model.int8.onnx" "$dst-sherpa\tokens.txt" $pairs "$ROOT\tmp\subset-ep$e.json" 0 2>&1 | Select-String -Pattern '"cer"' | ForEach-Object { $_.Line }
}
& $py2 "$ROOT\tools\cer-sherpa.py" "$ROOT\06-runs\sensevoice-7-ep11-sherpa\model.int8.onnx" "$ROOT\06-runs\sensevoice-7-ep11-sherpa\tokens.txt" $pairs "$ROOT\tmp\subset-ep11.json" 0 2>&1 | Select-String -Pattern '"cer"' | ForEach-Object { $_.Line }
Write-Output 'SUBSET-COMPARE-DONE'
