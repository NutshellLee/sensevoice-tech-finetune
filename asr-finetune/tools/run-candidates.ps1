$ErrorActionPreference = 'Continue'
$ROOT = 'D:\Study\asr-finetune'
$tags = @(@('single4','single4'), @('avg3','avg3'), @('avg5','avg5'), @('avg10','avg10'))
foreach ($t in $tags) {
  $stage = Join-Path $ROOT ("06-runs\_avg_" + $t[0])
  Write-Output "=== START $($t[1]) ==="
  & (Join-Path $ROOT 'tools\eval-candidate.ps1') $stage $t[1]
  Write-Output "=== END $($t[1]) ==="
}
Write-Output 'ALL-CANDIDATES-DONE'
