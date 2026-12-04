# 脚本

| 脚本 | 作用 |
|---|---|
| normalize_label.py | 标签归一化：中文连写、英文前后空格、小写、去标点、数字中文 |
| build_jsonl.py | 用文本清单和 wav 目录生成 FunASR 训练/验证 jsonl，跳缺失、去重、划分 |
| tts_synthesize.py | IndexTTS2 批量合成（需另装 index-tts 与 checkpoint，提供参考音） |
| eval_cer.py | sherpa-onnx 并行 CER，输出 summary 与逐条结果 |

路径都走参数，不写死本机目录。

## 依赖

```
funasr>=1.4
torch>=2.6
sherpa-onnx>=1.13
soundfile
numpy
```

indexTTS2 按官方仓库安装；`tts_synthesize.py` 只做调用封装。
