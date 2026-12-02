$ROOT = 'D:\Study\asr-finetune'
foreach ($tag in @('sv11-avg3','sv11-avg10')) {
  & (Join-Path $ROOT 'tools\eval-candidate2.ps1') (Join-Path $ROOT ("06-runs\._avg_" + $tag)) $tag 6
}
Write-Output 'CHAIN-B11-DONE'
