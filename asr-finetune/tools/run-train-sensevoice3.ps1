$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
chcp 65001 | Out-Null
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:CUDA_VISIBLE_DEVICES = '0'
$env:RANK='0'; $env:WORLD_SIZE='1'; $env:LOCAL_RANK='0'; $env:MASTER_ADDR='127.0.0.1'; $env:MASTER_PORT='26671'
$ROOT = 'D:\Study\asr-finetune'
$OUT = Join-Path $ROOT '06-runs\sensevoice-3'
New-Item -ItemType Directory -Force -Path $OUT | Out-Null
$LOG = Join-Path $ROOT 'tmp\logs\train-sensevoice-3.log'
$py = 'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
Set-Location 'D:\Study\funasr'
& $py funasr/bin/train_ds.py ++model="iic/SenseVoiceSmall" ++device="cuda:0" ++train_data_set_list="$ROOT/04-train-data/train_sv3.jsonl" ++valid_data_set_list="$ROOT/04-train-data/val_sv3.jsonl" ++dataset="SenseVoiceCTCDataset" ++dataset_conf.data_split_num=1 ++dataset_conf.batch_size=4000 ++dataset_conf.batch_type="token" ++dataset_conf.num_workers=2 ++dataset_conf.max_source_length=3000 ++train_conf.max_epoch=50 ++train_conf.lr=0.0002 ++train_conf.use_deepspeed=false ++train_conf.validate_interval=500 ++train_conf.save_checkpoint_interval=1000 ++train_conf.log_interval=10 ++scheduler_conf.warmup_steps=1500 ++output_dir="$OUT" 2>&1 | ForEach-Object { Write-Output $_; Add-Content -LiteralPath $LOG -Value ([string]$_) -Encoding utf8 }
