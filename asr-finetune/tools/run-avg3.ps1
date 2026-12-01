$py = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
$root = 'D:\Study\asr-finetune'
$run = "$root\06-runs\sensevoice-7"
$log = "$root\tmp\avg3-results.jsonl"
if (Test-Path $log) { Remove-Item $log -Force }
foreach ($c in @(@('3,5,6','avg3'), @('3,4,5,6,8','avg5'), @('2,3,4,5,6,7,8,9,10,11','avg10'))) {
  & $py "$root\tools\avg3.py" $run $c[0] $c[1] 2>&1 | ForEach-Object { Add-Content -LiteralPath $log -Value $_ -Encoding utf8; if ($_ -match '"score"') { Write-Output $_ } }
}
Write-Output 'AVG3-DONE'
