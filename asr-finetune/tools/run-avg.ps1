$py = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$root = 'D:\Study\asr-finetune'
$run = "$root\06-runs\sensevoice-7"
$pairs = "$root\tmp\subset-aishell-300.jsonl"
foreach ($combo in @(@('14,13,12','avg3'), @('14,13,12,11,10','avg5'), @('14,13,12,11,10,9,8,7,6,5','avg10'))) {
  & $py "$root\tools\avg-ckpt.py" $run $combo[0] $combo[1] $pairs 300 2>&1 | Select-String -Pattern '"cer"' | ForEach-Object { $_.Line }
}
Write-Output 'AVG-DONE'
