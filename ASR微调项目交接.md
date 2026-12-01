# ASR 微调项目交接单

最近更新：2026-12-01 23:45。用途：换新对话时读这一份就能接上。
规则只写在计划文档 `D:\Study\ASR微调数据集计划.md`（第 12 节定文档职责），本文件只记进度、产物、证据、下一步、阻塞、后台任务账本指针。
决策一律以计划文档为准，本文件不列决策；接续会话时先读本文件，再读计划文档。

## 1. 当前工作单元

第 2 档训练已完成：06-runs\sensevoice-9，job pwsh-238，2026-12-02 00:01 开跑、03:13 结束（退出码 0），15 epoch × 1175 步，产出 model.pt.ep1 至 ep15 共 15 个检查点。现在按计划 7.2 用固定混合子集（AISHELL 500 / CS 250 / 场景 250）给 15 个 epoch 打分，job pwsh-266，输出 tmp\scan-sv9-mixed.json。注意 FunASR 发现输出目录有 model.pt 会自动续训，重开前必须先删 06-runs\sensevoice-9\model.pt*。

## 2. 已完成

1. 第 2 档数据装配完成：04-train-data\train2.jsonl 11400 条 + val2.jsonl 600 条；池子 12000 = 合成 4200 / CS-Dialogue 3600 / AISHELL 朗读 4200，验证集三类各 200。技术词 8 个核心词在训练集中不同句子数：sensevoice 65、aishell 57、sherpa-onnx 60、funasr 54、onnx 115、int8 65、paraformer 58、cuda 57，均不低于 40；tech-bank 475 条全部进集（train 452 + val 23）。合成子集含英文单词占比 34.8%，CS 子集 46.7%。技术词句标签已按计划 3.4 去掉句子标点、保留专有名词拼写（sherpa-onnx 连字符保留），违规数只剩 67 条含数字的 int8 句，属 3.4 第 4 条例外。
2. 训练格式已转换：04-train-data\train_sv6.jsonl 11400 行 / val_sv6.jsonl 600 行；source_len 按秒乘 100 计算，加载端按 fs=16000 重采样（02-tts 下 TTS wav 实为 48kHz）。
3. 第 1 档结论：06-runs\sensevoice-6 全量 AISHELL 7176 条 sherpa int8 CER 2.88%、CS 500 条 9.94%、场景集 1482 条 8.98%（tmp\sherpa-aishell-ft6.json 等）。sensevoice-7 第 5 轮全量 2.87%（tmp\sherpa-aishell-ep5-par.json），第 11 轮 3.03%。前三平均模型全量 AISHELL 2.85%、CS 8.57%、场景集 9.44%（tmp\sherpa-aishell-avg3.json 等）。

## 3. 未完成

1. 第 2 档 100 条 AISHELL 同集检查已过：ep5 2.44%、ep10 2.37%、ep15 2.37%（基线 2.95%，无退化）。
2. 训练后按计划 7.2 选权重：每 epoch 在固定混合子集（AISHELL 500、CS 250、场景 250）打分，取最优单轮，再做前 3、前 5、前 10 权重平均。
3. 候选转 sherpa int8 跑三套全量，按计划 8.1 判。

## 4. 下一步

等 job pwsh-210 训练结束，按计划 7.2 用固定混合子集给 15 个 epoch checkpoint 打分。

## 5. 阻塞

无。

## 6. 后台任务账本与版本库

- 账本：D:\Study\asr-finetune\tmp\jobs-ledger.jsonl；当前训练日志见第 1 节。
- 版本库：D:\Study 已 git init，首次提交 12675e7（166 个文件、7.5MB）。只跟踪计划/方案/交接/术语/评测文档、INDEX、asr-finetune 下 tools、01-sentences、03-cs-dialogue、03-aishell-read、04-train-data、05-test 的清单；06-runs、02-tts、tmp、asr-test 语料不跟踪（体积太大）。改脚本或数据装配前后各提交一次，可 git diff / git revert 回滚。

## 7. 目标

持久目标：goal-05e8bfbd-4b39-437f-b166-ed0c311eebef，上限 300 轮。完成只认计划 8.1 三套验收全过。
