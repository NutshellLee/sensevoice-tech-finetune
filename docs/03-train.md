# 训练

## 配置

- 模型：SenseVoiceSmall，全参数微调
- 设备：cuda:0；batch 6,000 token；num_workers 2；max_source_length 3000
- 15 轮，lr 2e-5，warmup 400，fp32
- validate_interval 1230，save every 500，keep_nbest_models 15
- 输出目录 `runs/sensevoice-tier3`，开跑前删除旧 `model.pt*`

## 命令（示例）

```bash
python -m funasr.bin.train_ds \
  ++model=SenseVoiceSmall ++train_data_set_list=data/train.jsonl \
  ++valid_data_set_list=data/val.jsonl ++dataset_conf.batch_size=6000 \
  ++train_conf.max_epoch=15 ++train_conf.optimizer=AdamW \
  ++train_conf.lr=0.00002 ++train_conf.warmup_steps=400 \
  ++train_conf.fp32=true ++train_conf.output_dir=runs/sensevoice-tier3
```

## 实测

- 第 3 档：19,400 条，1,819 batch/轮，27,285 步，0.49 秒/步，约 3.7 小时；显存峰值 6.0GB（4070 Ti SUPER 16GB）
- 训练器会报 "Validation has no complete, finite acc metric" 警告，与第 2 档相同，不影响 epN 保存；它自带的 average_checkpoints 为空，权重平均在导出阶段自己做

## 检查点

每轮保存 `model.pt.epN`；中间检查点为 `model.pt.epN.500`，选权重只扫 `epN`。
