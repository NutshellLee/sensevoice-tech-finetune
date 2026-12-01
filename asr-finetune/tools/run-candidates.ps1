$ErrorActionPreference = 'Continue'
$ROOT = 'D:\Study\asr-finetune'
foreach ($tag in @('single4','avg3','avg5','avg10')) {
  $stage = Join-Path $ROOT ("06-runs\._avg_" + $tag)
  if (-not (Test-Path (Join-Path $stage 'model.pt'))) { Write-Output "SKIP $tag (no model.pt)"; continue }
  Write-Output "=== START $tag ==="
  & (Join-Path $ROOT 'tools\eval-candidate.ps1') $stage $tag
  Write-Output "=== END $tag ==="
}
Write-Output 'ALL-CANDIDATES-DONE'
