$ErrorActionPreference = 'Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:PYTHONIOENCODING = 'utf-8'
$ROOT = 'D:\Study\asr-finetune'
$py1 = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$py2 = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$stage = "$ROOT\06-runs\._avg_avg3"
$dst = "$ROOT\06-runs\sensevoice-7-avg3-sherpa"
& $py1 "$ROOT\tools\export-onnx.py" $stage 2>&1 | Select-String 'EXPORTED' | ForEach-Object { $_.Line }
& $py1 "$ROOT\tools\convert-sherpa.py" $stage $dst 2>&1 | Select-String 'int8' | ForEach-Object { $_.Line }
& $py2 "$ROOT\tools\cer-parallel.py" "$dst\model.int8.onnx" "$dst\tokens.txt" "$ROOT\tmp\aishell-pairs.jsonl" "$ROOT\tmp\sherpa-aishell-avg3.json" 4 2>&1 | Select-String '"cer"' | ForEach-Object { $_.Line }
& $py2 "$ROOT\tools\cer-parallel.py" "$dst\model.int8.onnx" "$dst\tokens.txt" "$ROOT\tmp\cs-en-pairs.jsonl" "$ROOT\tmp\sherpa-cs-avg3.json" 3 2>&1 | Select-String '"cer"' | ForEach-Object { $_.Line }
& $py2 "$ROOT\tools\cer-parallel.py" "$dst\model.int8.onnx" "$dst\tokens.txt" "$ROOT\tmp\scene-pairs.jsonl" "$ROOT\tmp\sherpa-scene-avg3.json" 4 2>&1 | Select-String '"cer"' | ForEach-Object { $_.Line }
Write-Output 'AVG3-FULL-DONE'
