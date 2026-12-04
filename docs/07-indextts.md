# IndexTTS2 安装与用法

本仓库的合成脚本 `scripts/tts_synthesize.py` 只做调用封装，IndexTTS 本体按官方仓库安装。以下命令以 2026-12 的 IndexTTS-2.5 为准。

## 安装

```bash
git clone https://github.com/index-tts/index-tts.git
cd index-tts
pip install -U uv
uv sync --all-extras          # Windows 上 DeepSpeed 可去掉 --all-extras 单独装
```

- Windows 需要 CUDA Toolkit 12.8 或更新，否则装依赖时报 CUDA 错误。
- 国内可换镜像：`uv sync --all-extras --default-index "https://mirrors.aliyun.com/pypi/simple"`。

## 下载模型

```bash
uv tool install huggingface-hub
hf download IndexTeam/IndexTTS-2.5 --local-dir=checkpoints
# 国内慢：export HF_ENDPOINT="https://hf-mirror.com"
# 或用 modelscope download --model IndexTeam/IndexTTS-2.5 --local_dir checkpoints
```

## 参考音

- 5 到 10 秒、单人、干净、无背景音乐的 wav；采样率 16k 或 22.05k 都行，模型内部会重采样。
- 参考音决定音色，换人就要换参考音；不要用带情绪的片段做参考。

## 用本仓库脚本批量合成

```bash
python scripts/tts_synthesize.py \
  --indextts-root /path/to/index-tts \
  --manifest data/tts-in.jsonl \
  --out-dir data/wav \
  --ref refs/speaker.wav
```

- `manifest` 每行 `{"id": "...", "text": "..."}`，text 用口语写法（英文按读音拆词）。
- 脚本会写 `indextts-meta.jsonl`，记录 id、时长、推理耗时；已存在的 wav 自动跳过，可续跑。
- 单进程顺序跑；并发会抢显存。

## 直接调用

```python
from indextts.infer_v2_5 import IndexTTS2
tts = IndexTTS2(cfg_path="checkpoints/config.yaml", model_dir="checkpoints", use_bf16=True)
tts.infer(spk_audio_prompt="refs/speaker.wav", text="这一段用中文读", output_path="out.wav", lang="ZH", verbose=False)
```

## 实测与限制

- 本机 RTX 4070 Ti SUPER 16GB，bf16，约 4 秒/条（短句），5200 条约 6 小时。
- 生成是 22.05k 左右，训练前统一重采样到 16k 单声道。
- 许可：Bilibili 模型许可，有用户数与营收门槛，商用前自行确认。

## 常见问题

- LFS 拉取失败：用 `GIT_LFS_SKIP_SMUDGE=1` 克隆，模型改用 hf download 下载。
- `uv` 命令找不到：按 `uv tool` 输出把工具目录加进 PATH。
- 显存不足：确认 `use_bf16=True`，缩短单条文本，或换更小 batch 的用法。
