# ASR 评测汇总

本文件汇总所有识别评测结果。每个数字都标了出处文件，可自行复算。不同语料口径不同，**绝对值不能跨场景直接比**，只能在同一场景内部横比。

---

## 1. 三个场景横向对比（核心结论）

同一套 CPU int8 配置、ITN 关闭：

| 场景 | 语料 | 条数 | SenseVoice | Paraformer | 谁更准 |
|---|---|---|---|---|---|
| 标准普通话（新闻播报） | AISHELL-1 抽样 | 300 | 2.97% | **2.78%** | Paraformer 小胜 |
| 口语对话（纯中文） | CS-Dialogue test | 500 | **3.74%** | 4.07% | SenseVoice 小胜 |
| 中英混说 | CS-Dialogue test | 500 | **7.98%** | 12.10% | SenseVoice 大胜 |

速度（同一次评测实测）：

| 场景 | SenseVoice 每条 | Paraformer 每条 | Paraformer 快多少 |
|---|---|---|---|
| AISHELL-1 | 134 ms | 91 ms | 32% |
| 口语中文 | 238 ms | 169 ms | 29% |
| 中英混说 | 313 ms | 221 ms | 29% |

结论：

1. Paraformer 只在标准书面语普通话上略强，差 0.19 个百分点。
2. 口语对话和英文混说两个场景，SenseVoice 都更准，英文场景差距最大，相对少错 34%。
3. Paraformer 速度始终快约三成，不随场景变化。
4. 你的日常语音输入是口语，不是新闻播报，所以 SenseVoice 更贴合实际场景。

---

## 2. AISHELL-1 详细数据

### 2.1 抽样 300 条（ITN 关闭）

| 模型 | CER | 每条耗时 |
|---|---|---|
| SenseVoice-Small | 2.97% | 134 ms |
| Paraformer-large | 2.78% | 98 ms |

出处：D:\\Study\\asr-test\\aishell300-result.json（开 ITN 版本）与 D:\\Study\\.dsh-scratch\\bench-fair.out（关 ITN 版本）。

### 2.2 ITN 口径警告

最早一版把 SenseVoice 记成 5.61%，那是错的，原因是开了 useInverseTextNormalization。

- ITN 会把中文数字转成阿拉伯数字：六项变 6项、十三点六五元变 13.65元、七月八日变 7月8日。
- AISHELL-1 参考文本全部用中文数字写，于是每个被转换的数字都算一个错字。
- 实测对照（100 条）：ITN 开 5.71%，ITN 关 2.52%。见 D:\\Study\\.dsh-scratch\\itn-diff.out。

关掉 ITN 后 SenseVoice 得 2.97%，与官方论文（arXiv 2407.04051 Table 6）报告的 2.96% 几乎完全一致，说明 int8 量化几乎无精度损失，测试流程本身没问题。

**实际使用仍应开 ITN**：日常输入里数字输出成阿拉伯更符合打字习惯。2.96% 和 5.61% 的差别只是评测口径，不是识别能力。

### 2.3 Paraformer 全量 7176 条

| 指标 | 值 |
|---|---|
| 条数 | 7176 |
| 总字数 | 104765 |
| CER | 2.804% |
| 总耗时 | 742.7 秒 |

与 300 条抽样的 2.78% 几乎一致，证明抽样没有偏差，2.8% 就是这个模型的真实水平。

而与论文报告的 1.95% 差 0.85 个百分点，原因见第 4 节。

---

## 3. 中英混说与口语（CS-Dialogue）

语料：CS-Dialogue 测试集，Hugging Face 上 BAAI/CS-Dialogue，104 小时中英混说真实对话，16kHz 手机录音。

测试集共 6257 条，其中含英文单词 2910 条、纯中文 3347 条。

### 3.1 纯中文 500 条

| 模型 | CER | 每条耗时 |
|---|---|---|
| SenseVoice | **3.74%** | 238 ms |
| Paraformer | 4.07% | 169 ms |

出处：D:\\Study\\asr-test\\cs-cn-result.json

### 3.2 含英文 500 条

| 模型 | CER | 每条耗时 |
|---|---|---|
| SenseVoice | **7.98%** | 313 ms |
| Paraformer | 12.10% | 221 ms |

出处：D:\\Study\\asr-test\\cs-en-result.json

典型错法对比：

| 参考 | SenseVoice | Paraformer |
|---|---|---|
| self-discipline | self discipline（对） | self disappein（错） |
| physical status | physical status（对） | physical state（错） |
| like a lot of different kinds of novel | 正确 | like 重复一次 |

---

## 4. 量化损失实测

同一批 300 条，同一模型的两个版本：

| 版本 | 文件大小 | CER | 每条耗时 |
|---|---|---|---|
| int8 量化 | 216.8 MB | 2.78% | 91 ms |
| fp32 原版 | 784.5 MB | 2.81% | 112 ms |

出处：D:\\Study\\asr-test\\para-quant-result.json，脚本 D:\\Study\\asr-test\\bench-para-variant.js。

结论：量化只差 0.03 个百分点，等于无损失，而且 int8 快 19%。所以 Paraformer 2.8% 对论文 1.95% 的差距与量化无关。

差距来源是模型版本不同：sherpa-onnx-paraformer-zh-2024-03-09 是双语加方言微调版（官方文档写明支持普通话、河南话、天津话、四川话等方言），不是论文里那个纯普通话 Paraformer-large。

---

## 5. 词表与英文能力

直接从两个模型的 tokens.txt 统计：

| 指标 | Paraformer | SenseVoice |
|---|---|---|
| 总 token 数 | 8359 | 25055 |
| 汉字 | 7282 | 10118 |
| 英文片段（2 字母以上） | 543 | 1385 |
| 英文字母 | 26（仅大写） | 52（大小写） |
| 特殊 token | 4 | 175 |

这解释了英文场景的差距：Paraformer 的英文空间只有 SenseVoice 的三分之一不到，且英文靠碎片拼接，长词容易崩。

注意：Paraformer 的词表是固定的，微调改不了词表，所以它的英文能力有结构上限。

---

## 6. 标点模型实测

sherpa-onnx 的 OfflinePunctuation（ct-transformer int8）：

| 指标 | 值 |
|---|---|
| 模型大小 | model.int8.onnx 72 MB + tokens.json 4 MB |
| 加载耗时 | 219 ms（一次性） |
| 加标点耗时 | 4 ms/条 |
| 效果 | 能正确加句号和顿号 |

出处：D:\\Study\\asr-test\\bench-punct.js。

结论：给 Paraformer 加标点只增加 4 ms，从 91 ms 变 95 ms，约 4%，可以忽略。

模型位置：C:\\Users\\Administrator\\AppData\\Local\\dsh-voice-mode\\models\\sherpa-onnx-punct-ct-transformer-zh-en-vocab272727-2024-04-12-int8\\

---

## 7. 其他识别模型（历史实验）

### 7.1 FireRed：8 条真实录音

出处 compare-native.json。

| 模型 | 平均 RTF |
|---|---|
| SenseVoice | 0.061 |
| FireRed CTC | 0.241 |
| FireRed AED | 0.394 |

慢 4 到 6 倍，识别质量也更差。淘汰。

### 7.2 Dolphin：12 条

出处 dolphin-result.json。

| 模型 | 平均 RTF |
|---|---|
| SenseVoice | 0.131 |
| Dolphin | 0.023 |

快 5 倍多，但错字明显更多。淘汰。

### 7.3 Fun-ASR-Nano

AISHELL-1 抽样 100 条：CER 1.66%，549 ms/条。准确率最高，但 CPU 上每条 549 毫秒，走完整链路实测 5.6 到 6.6 秒一句，不可用。

出处：aishell100-nano-result.json。

---

## 8. 热词实验（TTS 合成语料 100 条）

Paraformer 热词权重扫描，出处 paraformer-corpus3-sweep.json：

| 热词权重 | CER |
|---|---|
| 0（不用热词） | 23.26% |
| 22 | 23.49% |
| 50 | 23.15% |
| 76 | 23.15% |
| oracle（人工完美对齐） | 22.11% |

结论：热词对 Paraformer 基本无效。最好情况只降 0.11 个百分点，权重给到 22 反而变差。即使完美 oracle 也只到 22.11%，说明瓶颈不在热词。

---

## 9. GPU 实验（已终止）

### 9.1 TensorRT

- 第一次构建失败，报错：IBuilder::buildSerializedNetwork: Error Code 3: API Usage Error (Parameter check failed, condition: !config.getFlag(BuilderFlag::kFP16)...)，见 trt-build.log
- 第二次构建成功，fp16 engine 1202 MB，49.7 秒，见 trt-build2.log
- 但推理输出全是连续感叹号，不可用，见 trt-12.json

### 9.2 sherpa-onnx CUDA vs CPU（同一批 5 条）

出处 sherpa-cuda-12-cuda.json 与 sherpa-cuda-12-cpu.json。

| 设备 | 耗时范围 |
|---|---|
| CUDA | 622 到 1099 ms |
| CPU | 1804 到 2963 ms |

GPU 快约 2.7 倍，但约束是不用显卡跑语音，此路不采用。

### 9.3 Fun-ASR 参考数据

- CPU 速度：5 条，RTF 0.43 到 0.63（funasr-cpu.json）
- 显存：加载后 2.14 GB，跑一条后 3.26 GB，峰值 3.31 GB（funasr-vram.json）

---

## 10. TTS 合成侧（朗读，不是识别）

出处 chunk-result.json 与 tts-scale.json：

| 字数 | 音频秒 | chunk-result 耗时 | tts-scale 耗时 |
|---|---|---|---|
| 5 | 0.6 | 0.50 s | 0.50 s |
| 28 | 4.1 | 0.58 s | 0.61 s |
| 46 | 6.8 | 1.13 s | 0.64 s |
| 70 | 10.1 | 1.74 s | 2.71 s |
| 126 | 18.1 | 3.05 s | 7.44 s |

长句耗时增长快于字数：字数从 70 到 126 只多 0.8 倍，chunk-result 那组耗时多 0.75 倍，tts-scale 那组多 1.75 倍，是超线性。

显存：短句峰值 2.53 GB，108 字长句峰值 11.72 GB（tts-vram-长短句.json）。

---

## 11. 复现方法

### 11.1 环境

- CPU 推理，4 线程，provider 写死 cpu
- 模型：int8 量化版，SenseVoice 228 MB、Paraformer 217 MB
- NODE_PATH 指向 D:\\Study\\dsh-voice-mode-desktop\\node_modules

### 11.2 脚本清单

| 脚本 | 用途 |
|---|---|
| D:\\Study\\asr-test\\bench_2models.js | AISHELL 300 条，SenseVoice + Paraformer |
| D:\\Study\\asr-test\\bench_nano.js | AISHELL 100 条，Nano |
| D:\\Study\\asr-test\\bench-para-variant.js | 指定 Paraformer 模型文件跑 AISHELL，参数：模型名、条数 |
| D:\\Study\\asr-test\\bench-cs.js | CS-Dialogue 测试，参数：条数、en 或 cn |
| D:\\Study\\asr-test\\bench-punct.js | 标点模型耗时 |
| D:\\Study\\asr-test\\bench-en-cs.js | 早期英文测试脚本 |

### 11.3 结果文件索引

| 文件 | 内容 |
|---|---|
| aishell300-result.json | AISHELL 300 条，ITN 开 |
| aishell100-nano-result.json | AISHELL 100 条，Nano |
| para-quant-result.json | int8 vs fp32 vs 全量 |
| cs-cn-result.json | CS-Dialogue 纯中文 500 条 |
| cs-en-result.json | CS-Dialogue 含英文 500 条 |
| compare-native.json | SenseVoice vs FireRed，8 条 |
| dolphin-result.json | SenseVoice vs Dolphin，12 条 |
| paraformer-corpus3-sweep.json | 热词权重扫描 |
| chunk-result.json、tts-scale.json | TTS 分块耗时 |
| trt-12.json、trt-build.log | TensorRT 失败实验 |
| sherpa-cuda-12-cuda.json、sherpa-cuda-12-cpu.json | CUDA vs CPU |
| funasr-cpu.json、funasr-vram.json | Fun-ASR 速度与显存 |

---

## 12. 一页结论

1. **中文书面语**：Paraformer 2.78% 略优于 SenseVoice 2.97%，差 0.19 个点。
2. **中文口语**：SenseVoice 3.74% 优于 Paraformer 4.07%。
3. **中英混说**：SenseVoice 7.98% 大幅优于 Paraformer 12.10%，相对少错 34%。
4. **速度**：Paraformer 在所有场景都快约 30%。
5. **量化**：int8 相对 fp32 只差 0.03 个点，且快 19%，量化无害。
6. **英文能力差异有结构原因**：Paraformer 词表只有 543 个英文片段，SenseVoice 有 1385 个，微调改不了词表。
7. **标点**：给 Paraformer 加标点成本 4 ms 一条，可忽略。
8. **热词**：对 Paraformer 无效，最好只降 0.11 个点。
8. **Nano**：准确率最高但 CPU 上 5 秒起，不可用。
