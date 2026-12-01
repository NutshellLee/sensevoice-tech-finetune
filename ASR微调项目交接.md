# ASR 微调项目交接单

最近更新：2026-12-02 03:56。用途：换新对话时读这一份就能接上。
规则只写在计划文档 `D:\Study\ASR微调数据集计划.md`（第 12 节定文档职责），本文件只记进度、产物、证据、下一步、阻塞、后台任务账本指针。
决策一律以计划文档为准，本文件不列决策；接续会话时先读本文件，再读计划文档。

## 1. 当前工作单元

第 2 档 4 个候选权重正在跑三套全量评测，两条链并行：job pwsh-310 跑 single4 与 avg5，job pwsh-311 跑 avg3 与 avg10，各用 6 个进程（tools\eval-candidate2.ps1 + cer-parallel2.py，线程 1）。候选 stage 目录是 06-runs\._avg_<tag>，由 tools\avg-only.py 按 state_dict 平均生成，各 917 个张量。
速度基准（2026-12-02 05:00 实测，AISHELL 200 条）：1 进程 197 秒、4 进程 61 秒、12 进程 73 秒；sherpa int8 单条约 1 秒，进程数 6 左右最划算。每个候选依次导出 ONNX、转 sherpa int8、跑 AISHELL 7176 条（4 进程）、CS 500 条（3 进程）、场景 1482 条（4 进程），结果写 tmp\sherpa-aishell-<tag>.json、tmp\sherpa-cs-<tag>.json、tmp\sherpa-scene-<tag>.json。

## 2. 已完成

1. 第 2 档数据装配完成：04-train-data\train2.jsonl 11400 条 + val2.jsonl 600 条；池子 12000 = 合成 4200 / CS-Dialogue 3600 / AISHELL 朗读 4200，验证集三类各 200。技术词 8 个核心词在训练集中不同句子数：sensevoice 65、aishell 57、sherpa-onnx 60、funasr 54、onnx 115、int8 65、paraformer 58、cuda 57，均不低于 40；tech-bank 475 条全部进集（train 452 + val 23）。技术词句标签已按计划 3.4 去掉句子标点、保留专有名词拼写；违规数只剩 67 条含数字的 int8 句（3.4 第 4 条例外）。
2. 训练格式：04-train-data\train_sv6.jsonl 11400 行 / val_sv6.jsonl 600 行；source_len 按秒乘 100 计算，加载端按 fs=16000 重采样（02-tts 下 TTS wav 实为 48kHz）。
3. 第 2 档训练完成：06-runs\sensevoice-9，job pwsh-238，2026-12-02 00:01 开跑、03:13 结束（退出码 0），15 epoch × 1175 步，产出 model.pt.ep1 至 ep15。注意 FunASR 发现输出目录有 model.pt 会自动续训，重开前必须先删 06-runs\sensevoice-9\model.pt*。
4. 计划 7.1.5 的 100 条 AISHELL 同集检查已过：ep5 2.44%、ep10 2.37%、ep15 2.37%（基线 2.95%，无退化）。
5. 计划 7.2.2 混合子集打分完成（tmp\scan-sv9-mixed.json，AISHELL 500 / CS 250 / 场景 250），按 score 排序前 10：ep4 0.0246（2.43/9.02/10.20）、ep3 0.0104、ep2 0.0084、ep6 0.0084、ep9 -0.0038、ep5 -0.0049、ep7 -0.0051、ep10 -0.0088、ep11 -0.0111、ep1 -0.0221。最优单轮 ep4；候选为 single4、avg3（ep4,3,2）、avg5（ep4,3,2,6,9）、avg10（ep4,3,2,6,9,5,7,10,11,1）。
6. 第 1 档对照：sensevoice-6 全量 AISHELL 2.88%、CS 9.94%、场景 8.98%；前三平均 2.85%、8.57%、9.44%。

## 3. 未完成

1. 已有候选结果（sherpa int8 全量）：single4 AISHELL 2.76%（2895/104765）✓、CS 9.54%（3279/34384）✗、场景 9.24%（5095/55132）✗；avg3 AISHELL 2.76%（2888/104765）✓、CS 9.54%（3279/34384）✗、场景 9.38%（5169/55132）✗。avg5、avg10 还在跑（job pwsh-310 / pwsh-311）。
2. 对照 8.1 三条线（3.25 / 8.5 / 7.36）：AISHELL 过，CS 差 1.04 个点，场景差 1.88 个点。第 1 档对照：AISHELL 2.85、CS 8.57、场景 9.44。
3. 疑点：第 2 档 CS 比第 1 档差约 1 个点，场景也差 0.2 个点，但 AISHELL 更好；混合子集扫描显示越往后 CS 越差（ep4 9.02 → ep15 11.32），可能过拟合。
4. 待办：avg5/avg10 跑完；做 CS 与场景的错误归因，再按计划判第 2 档过没过、要不要进第 3 档。
5. 文件名冲突已发生：第 2 档 avg3 评测写 tmp\sherpa-{aishell,cs,scene}-avg3.json，把第 1 档 sensevoice-7 前三平均的同名结果覆盖了；第 1 档数字只能以本交接单第 2 节第 6 条为准（AISHELL 2.85、CS 8.57、场景 9.44）。之后第 2 档结果统一改名前缀 sv9-。
6. CS 错误集中在英文句：500 条里英文占比高的句子错得多，中文句错误少。场景错误集中在长句内容漂移。
2. 按计划 8.1 判定第 2 档是否过；过了即采用，没过且属覆盖不足则进第 3 档。

## 4. 下一步

等 pwsh-275 跑完，读 tmp\sherpa-aishell-*.json、sherpa-cs-*.json、sherpa-scene-*.json，对照 8.1 三条线（3.25% / 8.5% / 7.36%）判。

## 5. 阻塞

无。

## 6. 后台任务账本与版本库

- 账本：D:\Study\asr-finetune\tmp\jobs-ledger.jsonl。
- 版本库：D:\Study 已 git init，首次提交 12675e7（166 个文件、7.5MB）。只跟踪计划/方案/交接/术语/评测文档、INDEX、asr-finetune 下 tools、01-sentences、03-cs-dialogue、03-aishell-read、04-train-data、05-test 的清单；06-runs、02-tts、tmp、asr-test 语料不跟踪。改脚本或数据装配前后各提交一次，可 git diff / git revert 回滚。

## 7. 目标

持久目标：goal-05e8bfbd-4b39-437f-b166-ed0c311eebef，上限 300 轮。完成只认计划 8.1 三套验收全过。
