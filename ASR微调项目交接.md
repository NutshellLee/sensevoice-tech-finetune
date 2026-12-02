# ASR 微调项目交接单

最近更新：2026-12-02 19:40。用途：换新对话时读这一份就能接上。
规则只写在计划文档 `D:\Study\ASR微调数据集计划.md`（第 12 节定文档职责），本文件只记进度、产物、证据、下一步、阻塞、后台任务账本指针。
决策一律以计划文档为准，本文件不列决策；接续会话时先读本文件，再读计划文档。

## 1. 当前工作单元

第 2 档数据重做中，卡在文本纠错后的重合成与配比未定。

- 合成句文本审计已完成：25 处已确认错处改正（鲁班性→鲁棒性、onx→onnx、流逝→流式、raag→RAG、乌邦图→Ubuntu、gorke→Grok、明轩电竞之行→铭瑄电竞之心、铜场→大厂等），8 条剔除（5 条整句乱码：1509/0634/1498/0830/2530；3 条原词无法确定：2938/3369/3861）。修正后的句库在 01-sentences\train-fixed.jsonl，报告在 tmp\sentence-fix-report.json。
- 改过的 25 条文本变了，对应音频还是旧文本，必须按新文本重新合成后才能用；8 条直接不写进数据集。
- 第 2 档配比数字等用户给（合成、CS、朗读各多少条），给了才装数据开训。
- 旧权重已按用户决定清理：删掉 552.5GB（sensevoice-8 到 13 整个目录、sensevoice-7 除 ep3/ep5/ep6 外全部权重、各平均暂存目录），D 盘可用从 742GB 升到 1036GB。

## 2. 已完成（可作参考）

1. 第 1 档：06-runs\sensevoice-6 全量 AISHELL 2.88%、CS 9.94%、场景 8.98%；sensevoice-7 前三平均 2.85% / 8.57% / 9.44%。权重保留 sensevoice-6 及 7 的 ep3/ep5/ep6 与对应 sherpa int8，作回退参考。
2. 第 2 档 v3（sensevoice-9，已删权重）：四候选 AISHELL 2.75 到 2.76、CS 9.54 到 9.85、场景 9.24 到 9.38，两条线未过。结果在计划附录 E8。
3. 第 2 档 v5（sensevoice-11，全 index 合成，已删权重）：AISHELL 2.76 到 2.86、CS 9.76 到 11.61、场景 9.18 到 9.65，两条线未过。结果在计划附录 E9。
4. 纯真实数据诊断（sensevoice-12，已删权重）：ep5 AISHELL 2.67 / CS 14.93 / 场景 11.01，ep15 2.71 / 13.61 / 11.07，说明合成数据不能砍。结果在 tmp\sherpa-*-sv12-*.json。
5. 基线复现：CS 7.98%（tmp\base-cs.json）、场景 10.51%（tmp\base-scene.json），与计划 8.1 表一致。
6. 技术词效果：238 条技术句，基线 37.98%、微调后 14.07%，词表方向有效。

## 3. 未完成

1. 25 条修正句重新合成音频（引擎按原来分配的那一半）。
2. 配比数字未定，数据集未重装，未开训。
3. 第 2 档要按新数据重训，权重从预训练权重重新开始；旧模型只作参考。

## 4. 下一步

等用户给三个配比数字 → 重新合成 25 条 → build-tier2-v7 装数据（修正句库 + 新配比）→ build-sv-jsonl6 → 开训 → 按计划 7.2 选权重、跑三套全量。

## 5. 阻塞

等用户给配比数字。

## 6. 后台任务账本与版本库

- 账本：D:\Study\asr-finetune\tmp\jobs-ledger.jsonl。
- 版本库：D:\Study 已 git init（12675e7 起）。跟踪计划/方案/交接/术语/评测文档、INDEX、asr-finetune 下 tools、01-sentences、03-cs-dialogue、03-aishell-read、04-train-data、05-test 清单；06-runs、02-tts、tmp 不跟踪。

## 7. 权重保留与清理记录

- 2026-12-02 已执行清理：552.5GB。删除项：sensevoice-8/9/10/11/12/13 整目录、sensevoice-7 除 ep3/ep5/ep6 外全部权重、sensevoice-7-ep5/ep11/ep13/ep15 目录、所有 ._avg_* 暂存。
- 保留项：sensevoice-6 与 sensevoice-6-sherpa；sensevoice-7 的 ep3/ep5/ep6 与 sensevoice-7-avg3-sherpa；四个候选 sherpa int8（single4/avg3/avg5/avg10-sherpa）；tmp 下全部评测 JSON 与日志。
- 计划 7.1.12 与 7.2 第 1 条要求保留每轮权重，已执行。

## 8. 目标

持久目标：goal-05e8bfbd-4b39-437f-b166-ed0c311eebef，上限 300 轮。完成只认计划 8.1 三套验收全过。
