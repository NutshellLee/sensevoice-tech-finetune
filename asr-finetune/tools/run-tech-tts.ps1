$ErrorActionPreference = 'Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:PYTHONIOENCODING = 'utf-8'
$ROOT = 'D:\Study\asr-finetune'
$gpt = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$idx = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
New-Item -ItemType Directory -Force -Path "$ROOT\02-tts\wav-tech\gpt-sovits" | Out-Null
New-Item -ItemType Directory -Force -Path "$ROOT\02-tts\wav-tech\index-tts" | Out-Null
& $gpt "$ROOT\tools\tts_gptsovits.py" "$ROOT\02-tts\split-tech\gpt.jsonl" "$ROOT\02-tts\wav-tech\gpt-sovits" 0 42 2>&1 | Select-String '^DONE' | ForEach-Object { $_.Line }
& $idx "$ROOT\tools\tts_indextts.py" "$ROOT\02-tts\split-tech\index.jsonl" "$ROOT\02-tts\wav-tech\index-tts" 2>&1 | Select-String '^DONE' | ForEach-Object { $_.Line }
Write-Output 'TECH-TTS-DONE'
