# sensevoice-tech-finetune

用 2 万条合成+真实数据微调 SenseVoiceSmall，提升中文里夹英文技术词的识别。本仓库只放方法、脚本与配置，不含数据、模型权重和个人录音。

Fine-tune SenseVoiceSmall on 20k synthetic + real utterances to improve Chinese speech containing English tech terms. Code and docs only; datasets, weights and personal audio are not included.

## 结果（sherpa int8，CER %）

| 模型 | AISHELL 7176 | CS 500 | 场景 1482 | 技术词 200 | 新技术词 200 |
|---|---|---|---|---|---|
| 基础 SenseVoiceSmall | - | - | - | - | 23.39 |
| 第 2 档 sv18avg10 | 2.85 | 5.93 | 3.46 | 3.29 | - |
| 第 3 档 avg10 | 2.90 | 5.71 | 3.48 | 1.89 | 3.97 |

门槛：AISHELL ≤3.25、CS ≤8.5、场景 ≤3.35（场景基线 4.79）。第 3 档 AISHELL、CS 过线，场景 3.48 差 0.13，按计划停止，未采用。

## 环境

- GPU：NVIDIA RTX 4070 Ti SUPER 16GB，驱动 617.14
- 系统：Windows；训练用 Python 3.10.11、torch 2.6.0+cu124、FunASR 1.4.29
- 推理：sherpa-onnx 1.13.x（Python 与 Node 均可）
- 训练显存峰值约 6.0GB；第 3 档 27,285 步、约 0.49 秒/步、3.7 小时

## 数据

- 合成 10,000 条：indexTTS2 合成，文本按技术词库与历史用词自写
- CS-Dialogue 7,000 条：中文为主、带英文的真实对话
- AISHELL-1 朗读 3,000 条
- 训练 19,400 / 验证 600（三类各 200）

数据不随仓库分发，来源与许可见 [NOTICE.md](NOTICE.md)。

## 流程

1. 建文本与配额，标签归一化（[docs/01-data.md](docs/01-data.md)）
2. indexTTS2 合成与质检（[docs/02-tts.md](docs/02-tts.md)）
3. SenseVoiceSmall 全参数微调 15 轮（[docs/03-train.md](docs/03-train.md)）
4. 五套测试集 CER 评测（[docs/04-eval.md](docs/04-eval.md)）
5. epoch 扫描、权重平均、导出 sherpa int8（[docs/05-select.md](docs/05-select.md)）
6. 踩过的坑与已知限制（[docs/06-lessons.md](docs/06-lessons.md)）

## 脚本

- `scripts/normalize_label.py` 标签归一化
- `scripts/build_jsonl.py` 文本清单 + wav 目录 → FunASR 训练/验证 jsonl
- `scripts/tts_synthesize.py` IndexTTS2 批量合成（需另装 index-tts 与参考音）
- `scripts/eval_cer.py` sherpa-onnx 并行 CER

## 快速开始

```bash
pip install -r requirements.txt   # 训练侧：funasr torch sherpa-onnx
python scripts/normalize_label.py --in raw.jsonl --out clean.jsonl
# 训练命令见 docs/03-train.md
```

本机路径写在 `configs/paths.example.yaml`，复制为 `configs/paths.yaml` 后按实际改。

## 许可

代码 MIT；SenseVoiceSmall、CS-Dialogue、AISHELL-1 与 indexTTS2 各自遵循其原始许可，使用前请核对。
