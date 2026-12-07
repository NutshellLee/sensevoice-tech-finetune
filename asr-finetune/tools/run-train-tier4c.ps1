$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:CUDA_VISIBLE_DEVICES = '0'
$env:RANK='0'; $env:WORLD_SIZE='1'; $env:LOCAL_RANK='0'; $env:MASTER_ADDR='127.0.0.1'; $env:MASTER_PORT='26700'
$ROOT = 'D:\Study\asr-finetune'
$OUT = Join-Path $ROOT '06-runs\sensevoice-tier4c'
New-Item -ItemType Directory -Force -Path $OUT | Out-Null
$LOGDIR = Join-Path $ROOT 'tmp\logs'
New-Item -ItemType Directory -Force -Path $LOGDIR | Out-Null
Get-ChildItem $OUT -Filter 'model.pt*' -ErrorAction SilentlyContinue | Remove-Item -Force
$LOG = Join-Path $LOGDIR 'train-tier4c.log'
$py = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
Set-Location 'D:\Study\funasr'
& $py funasr/bin/train_ds.py ++model="iic/SenseVoiceSmall" ++device="cuda:0" ++train_data_set_list="$ROOT/04-train-data/train_sv_t4_final2.jsonl" ++valid_data_set_list="$ROOT/04-train-data/val_sv_t4.jsonl" ++dataset="SenseVoiceCTCDataset" ++dataset_conf.data_split_num=1 ++dataset_conf.batch_size=6000 ++dataset_conf.batch_type="token" ++dataset_conf.num_workers=2 ++dataset_conf.max_source_length=3000 ++train_conf.max_epoch=15 ++train_conf.lr=0.00002 ++train_conf.use_deepspeed=false ++train_conf.validate_interval=1230 ++train_conf.save_checkpoint_interval=500 ++train_conf.keep_nbest_models=15 ++train_conf.log_interval=20 ++scheduler_conf.warmup_steps=400 ++output_dir="$OUT" 2>&1 | ForEach-Object { Write-Output $_; Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
exit $LASTEXITCODE
