$ErrorActionPreference = 'Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:PYTHONIOENCODING = 'utf-8'
$ROOT = 'D:\Study\asr-finetune'
$py1 = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$py2 = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$run = $args[0]
$exp = Join-Path $ROOT "06-runs\$run"
$sherpa = Join-Path $ROOT "06-runs\$run-sherpa"
$env:EXPORT_DIR = $exp
& $py1 -c "import os; from funasr import AutoModel; m=AutoModel(model=os.environ['EXPORT_DIR'], device='cpu'); print(m.export(type='onnx', quantize=False))"
& $py1 (Join-Path $ROOT 'tools\convert-sherpa.py') $exp $sherpa
& $py2 (Join-Path $ROOT 'tools\cer-sherpa.py') (Join-Path $sherpa 'model.int8.onnx') (Join-Path $sherpa 'tokens.txt') (Join-Path $ROOT 'tmp\aishell-pairs.jsonl') (Join-Path $ROOT "tmp\sherpa-aishell-$run.json") 0 2>&1 | Tee-Object -FilePath (Join-Path $ROOT "tmp\logs\sherpa-$run.log")
