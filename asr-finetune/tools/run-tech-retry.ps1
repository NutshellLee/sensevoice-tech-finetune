$py1 = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$py2 = 'D:\Study\projects\index-tts\venv\Scripts\python.exe'
$root = 'D:\Study\asr-finetune'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:PYTHONIOENCODING = 'utf-8'
& $py1 "$root\tools\tts_gptsovits.py" "$root\tmp\retry-tech-gpt.jsonl" "$root\02-tts\wav-tech\gpt-sovits" 0 43 2>&1 | Select-String 'DONE' | ForEach-Object { $_.Line }
& $py2 "$root\tools\tts_indextts.py" "$root\tmp\retry-tech-index.jsonl" "$root\02-tts\wav-tech\index-tts" 2>&1 | Select-String 'DONE' | ForEach-Object { $_.Line }
Write-Output 'TECH-RETRY-DONE'