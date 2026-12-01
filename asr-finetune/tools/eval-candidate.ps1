# 计划 7.2.4：候选权重转 sherpa int8，跑三套全量
# 用法: .\eval-candidate.ps1 <stage_dir> <tag>
$ErrorActionPreference = 'Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:PYTHONIOENCODING = 'utf-8'
$ROOT = 'D:\Study\asr-finetune'
$py1 = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$py2 = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$stage = $args[0]
$tag = $args[1]
$dst = Join-Path $ROOT "06-runs\$tag-sherpa"
$log = Join-Path $ROOT "tmp\logs\cand-$tag.log"
$env:EXPORT_DIR = $stage
& $py1 -c "import os; from funasr import AutoModel; m=AutoModel(model=os.environ['EXPORT_DIR'], device='cpu'); print('EXPORTED', m.export(type='onnx', quantize=False))" 2>&1 | Tee-Object -FilePath $log | Select-String 'EXPORTED|Error|Traceback' | ForEach-Object { $_.Line }
& $py1 (Join-Path $ROOT 'tools\convert-sherpa.py') $stage $dst 2>&1 | Tee-Object -Append -FilePath $log | Select-String 'int8|Error|Traceback' | ForEach-Object { $_.Line }
& $py2 (Join-Path $ROOT 'tools\cer-parallel.py') (Join-Path $dst 'model.int8.onnx') (Join-Path $dst 'tokens.txt') (Join-Path $ROOT 'tmp\aishell-pairs.jsonl') (Join-Path $ROOT "tmp\sherpa-aishell-$tag.json") 4 2>&1 | Tee-Object -Append -FilePath $log | Select-String '"cer"|Error|Traceback' | ForEach-Object { $_.Line }
& $py2 (Join-Path $ROOT 'tools\cer-parallel.py') (Join-Path $dst 'model.int8.onnx') (Join-Path $dst 'tokens.txt') (Join-Path $ROOT 'tmp\cs-en-pairs.jsonl') (Join-Path $ROOT "tmp\sherpa-cs-$tag.json") 3 2>&1 | Tee-Object -Append -FilePath $log | Select-String '"cer"|Error|Traceback' | ForEach-Object { $_.Line }
& $py2 (Join-Path $ROOT 'tools\cer-parallel.py') (Join-Path $dst 'model.int8.onnx') (Join-Path $dst 'tokens.txt') (Join-Path $ROOT 'tmp\scene-pairs.jsonl') (Join-Path $ROOT "tmp\sherpa-scene-$tag.json") 4 2>&1 | Tee-Object -Append -FilePath $log | Select-String '"cer"|Error|Traceback' | ForEach-Object { $_.Line }
Write-Output "CANDIDATE-DONE $tag"
