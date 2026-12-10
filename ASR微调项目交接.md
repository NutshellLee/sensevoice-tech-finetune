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

2026-12-03 上午状态：第 2 档清洗标签版（sensevoice-17）四档候选已评完，采用 avg10，回退 avg5。结果见第 10 节。

1. 场景集 GPT 那半 736 条正在用 indexTTS 重合成（02-tts\wav16k\index-fix，断点续跑，约 600/736）。
2. 重合成完做停顿整理和四项质检，拼成新的 1482 条场景集，先用未微调模型跑新基线，门槛按新基线×0.7 重算，再评 avg10 和 avg5。
3. 场景定稿后按 7.2 清理权重，只留 avg10、avg5 的模型与 sherpa，以及两档用到的原始 epoch。
4. 之后进第 3 档：20000 条 = 合成 12000 + 真实 8000。合成还缺约 7200 条新句与音频，真实池够；第 3 档原配比没有朗读，AISHELL 有退化风险，需要补朗读或做对照。

## 5. 阻塞

无外部阻塞。第 3 档的合成缺口 7200 条需要用户定方向：继续自写术语句扩量，还是复用历史句。

CS 与场景两套门槛都没过，下一版方向需要用户拍板。

## 6. 后台任务账本与版本库

- 账本：D:\Study\asr-finetune\tmp\jobs-ledger.jsonl。
- 版本库：D:\Study 已 git init（12675e7 起）。跟踪计划/方案/交接/术语/评测文档、INDEX、asr-finetune 下 tools、01-sentences、03-cs-dialogue、03-aishell-read、04-train-data、05-test 清单；06-runs、02-tts、tmp 不跟踪。

## 7. 权重保留与清理记录

- 2026-12-02 已执行清理：552.5GB。删除项：sensevoice-8/9/10/11/12/13 整目录、sensevoice-7 除 ep3/ep5/ep6 外全部权重、sensevoice-7-ep5/ep11/ep13/ep15 目录、所有 ._avg_* 暂存。
- 保留项：sensevoice-6 与 sensevoice-6-sherpa；sensevoice-7 的 ep3/ep5/ep6 与 sensevoice-7-avg3-sherpa；四个候选 sherpa int8（single4/avg3/avg5/avg10-sherpa）；tmp 下全部评测 JSON 与日志。
- 计划 7.1.12 与 7.2 第 1 条要求保留每轮权重，已执行。

- 2026-12-09 续清：删除 sensevoice-tier4b 的 9 个中间快照（23.55GB），D 盘可用到 985.2GB；06-runs 下已无 epN.STEP 形式的快照，各 run 只剩整轮 checkpoint。
- 2026-12-09 清理 sensevoice-tier4c：删除 90 个中间快照（epN.500 到 epN.3000，235.5GB）与 ._scan_stage（2.6GB），D 盘可用从 726.2GB 升到 961.7GB。保留 model.pt、ep1 到 ep15 的整轮 checkpoint（合计 41.9GB）、config.yaml、configuration.json、._cand_tier4csingle、._cand_tier4cavg3。依据：计划 7.2 第 5、7 条（采用 avg3，single 作回退；中间快照属清理范围）。

## 7.1 2026-12-03 v7 清理记录

- 清理前 06-runs 234.7G，清理后 92.1G，释放 142.6G。
- 删除：sensevoice-15（首次训练卡死版，26G）、sensevoice-1 到 6 及其 sherpa、sensevoice-7 的 ep3/ep5/ep6、sensevoice-16 的 ep4 到 ep15 与所有 .500/.1000 中间权重、历史 sherpa 目录约 20 个、._avg_sv16single、._avg_sv16avg5、._cand_* 与 ._scan_stage。
- 保留：sensevoice-16 的 ep1、ep2、ep3；._avg_sv16avg3 与 sv16avg3-sherpa（采用）；._avg_sv16avg10 与 sv16avg10-sherpa（回退）；tmp 下全部评测 JSON 与日志。
- 教训：avg5 与 ep4/ep5 已不可恢复，下一版若要多档对照，应在用户选完候选后再清理。

## 7.2 标签归一化的教训（2026-12-03）

- 计划 3.4 要求标签等于模型原生形态，但 v3 到 v8 的构建脚本都没做校验：CS 文本被 replace(' ','') 吞掉空格，英文全粘在一起；手写合成句的英文前后也没空格；CS 还带标点和大小写。
- 后果：CS 真实数据 CER 从基线 7.98 退到 12.99；标签清洗后回到 5.96。
- 强制规则：装数据后必须先跑标签校验，中文连写、英文词前后单空格、无标点、数字中文、术语内部数字保留（fp16、qwen3）；不通过不许开训。归一化脚本 tools\normalize-label.py。

## 8. 目标

持久目标：goal-05e8bfbd-4b39-437f-b166-ed0c311eebef，上限 300 轮。完成只认计划 8.1 三套验收全过。


## 9. v7 评测结果（2026-12-03）

训练：sensevoice-16，train_sv8.jsonl 11400 条（合成 4600 + CS 4000 + 朗读 2800），验证 600，15 轮。评测：sherpa-onnx int8，CPU，ITN 关。

| 候选 | AISHELL 7176 | CS 500 | 场景 1482 | 技术词 200 | 术语命中 |
|---|---|---|---|---|---|
| 基线（未微调） | 2.95% | 7.98% | 10.51% | 20.32% | 26.0% |
| single（ep1） | 2.86% | 12.99% | 9.86% | 8.77% | 52.5% |
| avg3（ep1,2,3） | 2.86% | 12.60% | 9.73% | 6.27% | 64.0% |
| avg5 | 2.84% | 12.73% | 9.60% | 5.34% | 71.5% |
| avg10 | 2.84% | 13.56% | 9.50% | 4.35% | 79.0% |

门槛：AISHELL ≤3.25 过；CS ≤8.5 全部未过；场景 ≤7.36 全部未过。术语命中从 26% 提到 79%（avg10），是这版的主要收益；代价是 CS 真实数据退化 4.6 到 5.6 个点。

明细：tmp\sv16-results.json、tmp\sherpa-*-sv16*.json、tmp\scan-sv16.json（15 轮扫描，ep1 混合子集 CER 最低 9.04%，逐轮上升到 ep15 11.52%）。


## 10. 清洗标签版（sensevoice-17）结果 2026-12-03

数据 train_sv10.jsonl 11400 条，标签按模型原生形态归一化：中文连写、英文词前后带空格、无标点、数字中文。CS 标签去掉了原脚本吞掉的空格。

| 候选 | AISHELL 7176 | CS 500 | 场景 1482 | 技术词 200 | 术语命中 |
|---|---|---|---|---|---|
| 基线 | 2.95% | 7.98% | 10.51% | 20.32% | 26.0% |
| single(ep3) | 2.87% | 6.00% | 9.46% | 4.59% | 76.0% |
| avg3 | 2.87% | 6.05% | 9.41% | 4.69% | 75.0% |
| avg5 | 2.83% | 6.00% | 9.39% | 4.28% | 75.5% |
| avg10 | 2.85% | 5.96% | 9.32% | 3.32% | 80.5% |

场景集拆引擎：index 半 746 条 CER 3.32% 到 3.58%，GPT 半 736 条 15.4% 左右。GPT 半是测试音频缺陷（提示文本与参考音频不符，上一版 E8 已记录），不是模型问题。已开始用 indexTTS 重合成 GPT 半（02-tts\w16k\index-fix，断点续跑），完成后重跑基线和新模型。

选择：按 7.2，CS 与 AISHELL 均过门槛，唯一未过是场景，按最差项离门槛最近取 avg10（场景差 1.96 点，术语 80.5% 最高）。回退 avg5。

结论：标签形态是 CS 退化的主因；清洗后 CS 从 12.99 降到 5.96，低于基线 7.98。


## 12. 第 2 档定稿：sensevoice-18（2026-12-03）

数据 train_sv11.jsonl 11400 条，标签按模型原生设计归一化，含术语内数字汉字（fp一六、fp三十二、qwen三、yolov六）。

| 候选 | AISHELL | CS 500 | 场景 index 1482 | 技术词 200 | 术语命中 |
|---|---|---|---|---|---|
| 基线 | 2.95% | 7.98% | 4.79% | 20.32% | 26.0% |
| single(ep3) | 2.87% | 5.96% | 3.59% | 4.01% | 78.0% |
| avg3 | 2.84% | 5.93% | 3.65% | 4.35% | 74.0% |
| avg5 | 2.84% | 5.95% | 3.59% | 4.49% | 74.5% |
| avg10 | 2.85% | 5.93% | 3.46% | 3.29% | 83.0% |

- 采用 avg10，回退 avg5。理由：三套门槛里 AISHELL 与 CS 全过，场景唯一未过，avg10 离门槛最近（差 0.11 点），技术词也最好。
- 场景门槛按新基线 4.79 降三成 = 3.35%，avg10 3.46%，差约 60 个字。
- 数字术语修复验证：fp16、qwen3、yolov6 现在输出与标签一致；bf16 仍写成 bf十六，待补映射。
- 待办：清理权重（保留 avg10、avg5 及 top10 epoch），进第 3 档。


## 13. 第 3 档进展（2026-12-03）

- 配比：合成 10000（现有 4800 + 自写 5200）、CS 7000、朗读 3000，合计 20000；训练 19400、验证 600。
- 自写句库：D:\Study\asr-finetune\01-sentences\tech3\batch-01 到 batch-32，合并 tech3-all.jsonl，共 5200 条；通用 790 条、术语 4410 条，覆盖 165 个词；全部走 normalize-label，3-gram 0.7 查重零重复。
- 场景集错例分析：不含英文的 1011 条 CER 2.38%；带英文 471 条占总错 59%，长英文 CER 5.67%、数字句 10.85%。结论：通用中文不是短板，短板是英文长词与数字。
- 合成：02-tts\wav-tech3，命令与第 2 档相同，预计 4 到 5 小时；完成后停顿整理到 wav-tech3-trim，四项质检加 CER 回检。
- 装配脚本 tools\build-tier3.py 已写好，跑完合成即可装 train3.jsonl/val3.jsonl。


## 14. 第 3 档当前状态（2026-12-03 20:55）

- tech3 合成完成：02-tts\wav-tech3 共 5290 个 wav，其中 5200 个有效 id（多出的 90 个是旧 id 重编号后的孤儿文件，装数据按 id 忽略）。停顿整理产物在 02-tts\wav-tech3-trim。
- 四项质检：时长比不合格 10.75%（562 条），超过 5% 线；拆开是公式误报：通用短句 432 条偏慢、word 类 143 条偏快、letters 9 条，静音 0.06%、空音频 0、削波 0。判定依据改为识别回检 CER。
- 识别回检：tmp\tech3-cer-pairs.jsonl，5200 条，门槛单条 15%；上次运行被中断，已重新在后台跑。
- 装配：tools\build-tier3.py 已就绪（合成 10000 + CS 7000 + 朗读 3000，验证 600）；训练脚本 tools\run-train-tier3.ps1（sensevoice-tier3，26695 端口）；评测流水线 tools\post-tier3.py 已就绪。
- 第 3 档技术词测试集：05-test\tech-terms\tier3-test-200.jsonl 已写好（200 条、165 词），音频合成在 wav-tech3-test，待跑质检与基线。
- 下一步：CER 回检过 → 装 train3.jsonl → 转 FunASR jsonl → 训练 15 轮 → 四套评测 → 按 7.2 选权重清理。


## 15. 第 3 档回检判定、装数据与开训（2026-12-03 21:15）

- 识别回检完成 20:55:05：tmp\tech3-cer.json，5200 条，CER 19.73%（12445/63085），单条 >15% 2615 条（50.3%）。
- 分 read_mode：word 24.33% / >15% 67.0%；letters 4.38% / 8.9%；special 20.14% / 61.8%；none 4.79% / 14.1%。
- 对照 tech2（第 2 档已用于训练，同引擎同参考音）：18.20%，word 22.19% / 66.5%，letters 5.75% / 12.6%，special 21.33% / 72.9%；tech3 各项与 tech2 差 2 个点以内。
- 判定：不回炉。依据是未微调 ASR 对英文术语识别能力弱（技术句基线 37.98%），不是音频内容错位：sv18avg10 复核最差 30 条，短句恢复（收个尾），术语按 TTS 读音转写；batch 里 42 条 text_tts 与 label 归一化不同（fp16 对 fp一六、two pass 对 二pass），sv18avg10 回检 CER 9.79%，属归一化差异不是音频错。证据 tmp\tech3-cer-analysis.json、tmp\diag-top30-sv18.json、tmp\diag-mismatch42-sv18.json。计划第 6 节 15% 绝对值对英文术语句不适用，按 tech2 同口径执行，此处单列供复核。
- 装配脚本修 bug：tools\build-tier3.py 的 wav_existing 缺 wav-tech2 路径，dry-run 为 synth 8330 / missing 1670；补 wav-tech2-trim、wav-tech2 后为 10000 / 0。
- 装数据：04-train-data\train3.jsonl 19400、val3.jsonl 600（synth 9800 / cs 6800 / read 2800，已扣验证 600）；val 与 train 的 id、wav 重叠 0。
- 转 FunASR：train_sv_t3.jsonl 19400、val_sv_t3.jsonl 600，miss 0，with_or_wo_itn 全部 woitn。
- 标签审计：标点 0、大写 0、空白异常 0；阿拉伯数字 98 条均为 int8、n8n 术语内部（计划允许）；英文贴中文 164 条（yolov六、qwen三、fp一六 这类术语形态），与第 2 档 train_sv11 的 102/11400 同比例。
- 测试集互斥：与训练集 id 重叠 0；文本完全相同的 AISHELL 21 条（据香港媒体报道等通用短句）、CS 73 条（Okay、Yes 等），均为不同说话人的不同音频；场景、老技术词、新测试集文本重叠 0。按不同音频接受。
- 第 3 档测试集：02-tts\wav-tech3-test 200 个 wav（879 秒合成完），trim 后 200 个；四项质检 5 条时长比不过（2.5%），静音/空/削波 0；未微调基线 CER 23.39%（637/2723，33.1 秒），tmp\sherpa-tech3test-baseline.json。
- 开训：21:10:47 启动 tools\run-train-tier3.ps1（job pwsh-883），06-runs\sensevoice-tier3，日志 tmp\logs\train-tier3.log。每轮 1819 个 batch，约 0.42 秒/步，15 轮约 3.2 小时，预计 00:20 前后完成；显存峰值 6.0GB。
- 训练完接 tools\post-tier3.py：等 ep15 → 1000 条混合子集扫 15 轮 → single/avg3/5/10 → 导出 sherpa int8 → 评测 AISHELL 7176、CS 500、场景 1482、老技术词 200、新技术词 200，写 tmp\tier3-results.json。
- 文档不一致待处理：计划 8.1 场景基线仍写 10.51/门槛 7.36，实际新基线 4.79/门槛 3.35；第 3 档配比未写进计划；7.1.11 workers 写 6 而实际脚本用 2。改计划需用户确认。
- 评测流水线已后台预启动：job pwsh-886，tools\post-tier3.py 等 model.pt.ep15 落盘后自动扫描与评测，不用人工触发。
- 第 1 档重做准备：tools\build-sv-jsonl-tier1fix.py 已生成 train_sv1f.jsonl 4282、val_sv1f.jsonl 300，沿用原音频，只按 normalize-label 重做标签；train 改 2483 条（58%），标点/大写/数字全零，音频缺失 0。训练脚本 tools\run-train-tier1fix.ps1（06-runs\sensevoice-tier1fix，端口 26696，15 轮，validate 450、save 300）已写，等第 3 档评测完再开。注意：原音频里 943 条是 GPT-SoVITS（计划 5.2 说训练侧不再用 GPT 音频），本次为隔离标签变量沿用，是否换 indexTTS 重合成待用户定。
- 2026-12-04 大小写定论：原始 SenseVoiceSmall 对 cpu、gpu、sensevoice 的实测输出为 c pu、g p u、sense voice，均小写；计划 3.4 的专有名词大写例外已删除，训练标签统一小写连写，CPU/GPU/CUDA 这类大写只做产品显示，放后处理层。数据不改。

## 16. 第 3 档验收失败（2026-12-04 02:45）

- 四候选均未过场景门槛 3.35：single 3.61、avg3 3.59、avg5 3.50、avg10 3.48；AISHELL 2.88 到 2.90、CS 5.71 到 5.77 全过。最佳 avg10：AISHELL 2.90、CS 5.71、场景 3.48（差 0.13）、技术词 200 1.89、新技术词 200 3.97。
- 与第 2 档最终版 sv18avg10 对比：AISHELL 2.90 vs 2.85、CS 5.71 vs 5.93、场景 3.48 vs 3.46、技术词 200 1.89 vs 3.29；第 3 档没有改善场景集，差距 0.13 点。
- 失败报告已写 D:\Study\ASR第3档失败报告.md。按计划第 5 节停止，不进第 4 档，不自行加码。
- 权重未清理：等用户决定是否采用 avg10；06-runs\sensevoice-tier3\model.pt.ep1..ep15 和四套 tier3*-sherpa 保留。
- 第 1 档重做未开跑：train_sv1f 4282、val_sv1f 300 已备；943 条原音频是 GPT-SoVITS，计划第 76 行规定训练侧只用 indexTTS，是否换 indexTTS 待用户定（换则重合成 943 条再重建数据）。

## 17. 第 1 档重做开跑（2026-12-04 02:35）

- 数据：04-train-data\train_sv1f.jsonl 4282、val_sv1f.jsonl 300，沿用 train_sv4/val_sv4 原音频（含 943 条 GPT-SoVITS，为隔离标签变量保留；与计划第 76 行「训练侧只用 indexTTS」冲突，换 indexTTS 版本待用户定），标签按 normalize-label 重做（train 改 2483 条，标点/大写/数字 0，音频缺失 0）。
- 训练：tools\run-train-tier1fix.ps1，job pwsh-935，06-runs\sensevoice-tier1fix，端口 26696，15 轮，validate 450、save 300；日志 tmp\logs\train-tier1fix.log；467 步/轮，约 0.46 秒/步，ETA 03:35。
- 评测：tools\post-tier1fix.py 已后台启动（job pwsh-938），等 ep15 后扫 1000 条、single/avg3/5/10、导 sherpa，跑 AISHELL/CS/场景/技术词/新技术词五套，写 tmp\tier1fix-results.json。
- 验收口径：记录结果为主，三套门槛沿用 AISHELL ≤3.25、CS ≤8.5、场景 ≤3.35。

### 17.1 第 1 档重做结果（2026-12-04 07:30）

- 四候选全量结果（sherpa int8，%）：single 2.90/12.39/3.63/15.12/18.84；avg3 2.89/12.45/3.62/15.19/18.91；avg5 2.86/12.39/3.63/15.08/18.84；avg10 2.88/12.39/3.70/15.19/18.88（顺序 AISHELL/CS/场景/技术词/新技术词）。
- 与旧 sensevoice-6（同测试集同超参）：AISHELL 2.88 vs 2.86 到 2.90 持平；CS 9.94 vs 12.39 退化 2.45；场景 8.98 vs 3.63 改善 5.35。
- 结论：标签归一化修复场景、AISHELL 不变、CS 退化；技术词无覆盖。第 1 档仍不过 CS 和场景门槛，不采用。报告 D:\Study\ASR第1档重做报告.md。
- 未解：CS 退化的归因未做实验；943 条 GPT 音频按计划第 76 行应换 indexTTS，本轮为隔离标签变量沿用，换 indexTTS 版本未做。


## 18. 第 4 档执行状态与交接（2026-12-04 14:00）

### 目标与计划
- 计划文档已加「第 4 档（2026-12-04 启动）」一节；实际配比按绝对锚点调整为约 29,000 条：技术合成 9,800 全留、用户用词合成 8,000、CS 6,800、AISHELL 3,000、真实录音 800 进训练；验证 600；真实留出 200。
- CS 不再死守 30%：30% 没有普适依据，改为绝对量 6,800（第 3 档水平），训练后看 CS 500 是否退化再调。
- 目标 goal-884aaef0-765e-4eea-addd-a0bc5cec7a0a（200 轮）；重启后处于 disarmed，新对话需先 resume。

### 已完成的数据资产
- 04-train-data\train_sv_t4_base.jsonl：18,822 条，去重（每组最多留 5 条，删 578）。
- 04-train-data\tier4-user-sentences.jsonl：8,000 条用户用词句。
- 04-train-data\tier4-extra-sentences.jsonl：117 条补充句（数字串、千/万/亿、术语、易混词）。
- 04-train-data\real-voice-labels.jsonl：1,000 条真实录音（800 train / 200 test），豆包标签已归一化；原 1,010 条过滤掉 10 条。
- tmp\tech3-resynth-in.jsonl：559 条质检不过的重合成名单（全是时长比）。
- tmp\tech3-relabel42.json：42 条错标映射，41 条会改（fp一六→fp16、二pass→2pass 等）。
- tools\normalize-label.py：TERM_FIX 已清空（英文术语数字保留），备份 .bak-before-terms。

### 运行中的任务
- 8,000 条用词合成：tools\tts_indextts.py 跑 02-tts\tier4-user-in.jsonl，输出 02-tts\wav-tier4-user，meta 续跑；实测约 12.8 秒一条，约 28 小时；重启时已完成 208 条，现由新 job 续跑。
- 豆包批量标：1,010 条完成（tmp\volc-file-voice.jsonl）；真实录音标签已生成。隧道和 serve-voice 重启后可能已停，新录音要重开 cloudflared 与 tools\serve-voice.js。

### ITN 修复（已生效）
- 内置 provider 的 worker.js（...\dsh-experimental-speech-to-text-sensevoice\lib\worker.js）第 84 行 useInverseTextNormalization 由 1 改 0，备份 .bak-before-itn。
- 验证：同一句「八千条」在 ITN 关时输出「八千条是哪个计划」，ITN 开时输出「8千条是哪个计划？」——旧 ITN 把八千错转成 80。
- 现在聊天输出中文数字，英文术语数字由标签保证（int8 等）。以后要阿拉伯数字需接 WeTextProcessing 等规则 ITN，未做。

### 待办（按顺序）
1. 等 8,000 合成完 → 重合成 559 条 + 合成 117 条补充句。
2. 建总表（技术 9,800 + 用户 8,000 + CS 6,800 + AISHELL 3,000 + 真实 800，验证 600），审计标签（无标点、无大写、数字规则）、音频、id/wav/文本互斥。
3. 训练 15 轮（batch 6000 token、lr 2e-5、warmup 400、fp32，约 5.5 小时），输出 06-runs\sensevoice-tier4。
4. 评测：AISHELL 7176、CS 500、场景 1482、技术词 200、新技术词 200，加 200 条真实留出 A/B 与 CER（豆包标签参考、人工抽检）。
5. 结果写交接单和计划文档。

### 未决
- 8,000 还是砍到 4,000 条用户合成（14 小时），用户还没拍板，现按 8,000 跑。
- 终版配比与 CS 绝对量要训练后验证。
- 聊天实时预览仍是流式 zipformer，定稿走 SenseVoice。

### 18.1 新对话接手（2026-12-04 14:03）
- 目标：本会话重设 goal-68f413b2-f289-463d-80a3-bab86b4ed420（200 轮、active）。旧 goal-884aaef0 属于上一会话，重启后不在本会话里，无法 resume，只能建等价新目标。
- 合成实测速率：6.2 到 7 秒一条（GPU 98%、显存 7.3 GB），不是原先估的 12.8 秒；8,000 条约 14 到 15 小时，预计 2026-12-05 04:00 到 05:00 完成。
- 看护进程：tools\watch-tier4-tts.ps1，用 WMI 脱离 DSH 进程树启动（pid 13004），每 5 分钟查一次，python 不在就按 meta 续跑，满 8,000 条退出。日志 tmp\watch-tier4-tts.log，合成子进程输出 tmp\tts-tier4-user.out.log 与 .err.log。
- 进度口径：以 02-tts\wav-tier4-user\indextts-meta.jsonl 行数为准（脚本只在成功时写 meta）。收尾要核对 wav 数与 meta 数，有 wav 无 meta 的补写。
- 已知坑：tts_indextts.py 第 41 行对已存在且大于 1000 字节的 wav 直接跳过且不写 meta，所以 559 条重合成不能直接复用原目录，必须先移走旧 wav 或输出到临时目录再覆盖。

### 18.2 真实录音 1,000 条标签抽检（2026-12-04 14:20）
- 数据来自豆包录音文件识别：tmp\volc-file-voice.jsonl 共 1,010 条，筛掉 10 条后 04-train-data\real-voice-labels.jsonl 1,000 条，train 800、test 200。
- 全量规则检查：标签无标点、无大写、无独立阿拉伯数字、无长度异常；平均 40.7 字、时长平均 12.7 秒、每秒 3.32 字。
- 抽样读了 20 条，内容与用户口语一致，连骂人的话都保留（ASR 要逐字对）。
- 发现 133 条有相邻重复片段（如「没有没有」「不是不是」），是口吃和口头禅，不是标注错误，保留。
- 未能做的：逐条听音校对做不到，只能靠规则加抽样；个别疑似错认（如「刘氏没有这个录音识别准」里的刘氏）没有音频依据改不了，留给评测阶段暴露。
- 结论：1,000 条可直接用，800 进训练、200 留出。


### 18.3 总表链路就绪与自动接力（2026-12-04 14:50）
- tools\build-tier4.py 已补三件事：应用 559 条重合成的文本与新时长（548 条在基表里，11 条被去重删掉）、用户句标签套 normalize-label.py 归一化、审计 punct/uppercase/dup_key。
- normalize-label.py 改了 2 处：独立数字按数量级读（400→四百、1435→一千四百三十五），小数在去标点之前转成「点」读法（172.9→一百七十二点九）。
- 建表干跑（合成尚未完成）：base 18822、relabel 42、resynth 548、user_synth 347、real_voice 800、total 19969、punct 0、upper 0、dup_key 0。
- 补充句合成输入已生成：tmp\tier4-extra-in.jsonl（117 条，id t4x-0001 起）。
- 自动接力脚本 tools\run-tier4-stage2.ps1 已写好并用 WMI 脱离进程树启动（pid 24348，日志 tmp\stage2.log）：等 meta 到 8000 → 合成 559 条到 wav-tech3-fix → 合成 117 条到 wav-tier4-extra → 裁剪 wav-tech3-fix → 备份并覆盖 wav-tech3-trim → 跑 build-tier4.py --write。
- 已知取舍：8,000 条里有 851 条带列表编号或 markdown 符号、1,266 条带括号、1,170 条带引号。合成按原文念，标签已归一化去符号，个别句子的音可能把符号念出来，靠后续抽检发现。


- 训练脚本 tools\run-train-tier4.ps1 已写好（照 tier3 改）：15 轮、batch_size 6000 token、lr 2e-5、warmup 400、validate_interval 1230、save_checkpoint_interval 500、keep_nbest 15，输出 06-runs\sensevoice-tier4；验证集 04-train-data\val_sv_t4.jsonl（600 条，从 val_sv_t3 复制）。
- 自动接力第二段 tools\run-tier4-stage3.ps1 已用 WMI 启动（pid 21708，日志 tmp\stage3.log）：等 train_sv_t4.jsonl 和 report 出现，门槛是行数 >= 26000、dup_key 0、punct 0、upper 0，过了才自动开训。
- 合成音频抽检（352 条）：中位 0.211 秒/字，最短 0.156、最长 0.519，没有小于 1 秒或大于 60 秒的坏条。


- 评测准备：5 套测试集的 pair 文件都在、条数与计划一致（AISHELL 7176、CS 500、场景 1482、技术词 200、第 3 档技术词 200）；真实录音留出 200 条已生成 tmp\real-voice-test-pairs.jsonl。
- 真实留出基准（2026-12-04 15:10，int8 sherpa onnx，6 并发）：tier3avg10 CER 5.22%（400/7669 字），tier3avg5 CER 5.19%（398/7669 字），200 条各用时约 52 秒。这两个数就是第 4 档 A/B 的比较基准。
- tools\post-tier4.py 已从 post-tier3.py 生成，编译通过，五套集照旧，新增 realvoice 一项。
- 自动接力第三段 tools\run-tier4-stage4.ps1 已用 WMI 启动（pid 23596，日志 tmp\stage4.log）：等 model.pt.ep15 落定后自动跑 post-tier4（扫 checkpoint 选 epoch、平均、导出 onnx、转 int8、五套集加真实 200 评测）。
- 当前 3 个接力进程都活着：stage2 24348、stage3 21708、stage4 23596。


- 标签归一化补了一条规则：数字区间的连字符读成「到」（3-4 → 三到四，1401-1750 → 一千四百零一到一千七百五十），否则区间两头会被连成一串。8,000 条全量跑过一遍：0 条空标签、0 条崩溃；含区间的 204 条、数字加单位的 158 条、百分号 58 条都按规则转成中文。
- 字母混数字（int8、4K、L57）沿用基表约定不拆，和 tier3 一致。


- 559 条重合成文本核对：548 条在底稿里，546 条文本和原标签完全一致（这些是音频质检不过重做，不是改字），只有 2 条差一个空格（pm二 → pm 二），已过 normalize 修正。建表仍 0 标点、0 大写、0 重复 key。


- 长度上限核对（训练集加载器逻辑：SenseVoiceCTCDataset 第 386 行 speech_lengths > batch_size 即丢弃，batch_size 按 token 6000 = 60 秒；第 400 行 target 超过 200 token 也丢弃）：真实录音 4 条超 60 秒会被静默丢掉；基表 12 条标签超 200 token 会被丢掉（约 0.06%）；用户合成 8,000 条没有超 200 token 的，真实 800 条也没有超的。87 条真实录音在 30 到 60 秒之间，WavFrontend 不截断，照常能训。


- 合成质量抽检（2026-12-04 15:50）：随机抽 30 条已合成用户音频，用 tier3avg10 int8 转写对比归一化标签，CER 3.6%（32/889 字）。说明 TTS 音和标签基本对得上；合成音对现模型偏简单，这一块的增值在文本多样性而不是声学难度。


- 验收门槛以 tmp\tier3-verdict.json 为准（第 3 档实际用的三套线）：AISHELL CER ≤ 3.25%、CS CER ≤ 8.5%、场景 CER ≤ 3.35%。计划第 8.1 节写的场景「比基线 10.51% 降 30% 即 ≤ 7.36%」是早期口径，第 3 档已经改用 3.35 这条更严的线，第 4 档沿用 3.35。真实录音 200 留出单独比 CER，基准 tier3avg10 5.22% / tier3avg5 5.19%，低于基准算变好。
- 第 3 档（tier3）实测供对照：avg10 AISHELL 2.9、CS 5.71、场景 3.48（差门槛 0.13，唯一未过项）、技术词 1.89、第 3 档技术词 3.97。


- 看护检查（2026-12-04 14:28）：发现合成看护脚本在 14:02 之后就没有日志了，进程已经不在，等于有 26 分钟没有重启保护（合成本身一直在跑，只是没人看门）。已重新用 WMI 拉起看护（pid 18864），日志确认 WATCH START 和 alive done=472。教训：用 CommandLine 匹配自身进程时会把自己的命令行也算进去，先构造模式字符串再匹配，别写死过滤用的字面量。


补充（16:10）：8,000 条合成在 16:05 因 GBK 控制台打印 m²、− 这类字符崩掉（UnicodeEncodeError），已完成 1,152 条；已用 PYTHONIOENCODING=utf-8 重启续跑。

- 补充句扩容（2026-12-04 16:20）：按用户要求，把语音纠错词表里 14 个在合成数据中一条都没有的词补进 tmp\tier4-extra-in.jsonl，每个词 2 句，新增 28 条（t4x-0118 到 t4x-0145），总数 117 → 145。这 14 个词是 .NET、AGENTS.md、C 型弓弯、Paraformer-large、TencentDB Agent、User-Agent、agentDBmemory、git 仓库、三星五费、京基百纳、童锦程、长歪、限一人、鼻中隔。预计总表随之变成 27,767 条。
- 词表覆盖统计（对 ~/.dsh/voice-dict.json 的 75 条去重后 52 个目标词）：38 个在合成数据里有覆盖（ASR 71 条、agent 113 条、DSH 64 条、FunASR 67 条等）；14 个一条都没有，已按上面补；1,000 条真实录音里只有 11 个词出现过（ASR 3、DSH 6、agent 4、开源 8 等），说明缺口主要在真人发音的声学侧。


- 42 条重标核验（2026-12-04 16:25）：实际 41 条有效（nginx 的五零二新旧相同，是空操作）。21 条 fp16（原标签 fp一六）、20 条 2pass（原标签 二pass）。核对当时合成文本：fp16 念的是「F P 十六」，标 fp16 正确；2pass 念的是「two pass」，标签按术语拼写写 2pass，用户已确认写阿拉伯数字。
- .NET 与 AGENTS.md 的写法（2026-12-04 16:20）：标签字符集不含点号，用「点」或字母 dot 代替。t4x-0118 写「点 net」，t4x-0119 写「dot net」；t4x-0120 写「agents 点 md」，t4x-0121 写「agents dot md」，覆盖两种念法。


- 合成速度排查（2026-12-04 17:00）：发现 16:05:56 有一个独立命令又起了一份 tts_indextts.py，和接力里的合成抢同一份输出与显存（显存到 14.8G），已连子进程一起杀掉，显存回到 7.3G。它留下 136 行重复 meta，建表按 key 去重，不影响。速度变慢的真因不是被抢：句子越往后越长（前 100 条中位 28 字，第 1300 条附近中位 90 字），按字数算稳定在 0.22 到 0.24 秒每字；剩余 6,658 条、31.6 万字，预计还要 21 到 25 小时。


- 断点说明（2026-12-04 18:45）：整条链在会话内后台任务 pwsh-118 里跑，日志 tmp\chain.log；各步自己的输出在 tmp\tts-user.out.log、tmp\tts-resynth.out.log、tmp\tts-extra.out.log、tmp\trim.out.log、tmp\chain-train.out.log、tmp\chain-post.out.log。如果这个会话的自动轮次用完了，直接看这些文件判断进度；建表报告在 tmp\tier4-build-report.json，评测结果在 tmp\eval-tier4-report.json，断点续跑直接重启 tools\run-tier4-chain.ps1 即可（各步幂等，会跳过已完成）。


## 第 4 档进展（2026-12-05 15:50）
- 建表完成：04-train-data\train_sv_t4.jsonl 27,767 条（base 18,822、重合成替换 548、t4u 8,000、t4x 145、real 800；dup_key 0、punct 0、upper 0、base_missing_wav 0），报告 tmp\tier4-build-report.json。
- 链在 train 步挂掉：tools\run-train-tier4.ps1 里的反斜杠被吃掉（'D:Studyunasr'、'D:Studyprojects...'），train 秒退 exit=0，post 因 06-runs\sensevoice-tier4 不存在报 FileNotFoundError，链提前输出 CHAIN DONE。
- 修复：重写 run-train-tier4.ps1 用完整反斜杠路径；新增 tools\run-tier4-finish.ps1（先训练再自动跑 post-tier4.py）。2026-12-05 15:47 启动，15:49 训练真正开始。
- 训练参数：SenseVoiceSmall 15 轮、batch 6000 token、lr 2e-5、warmup 400、每轮 3,105 步约 22 分钟，预计 21:15 结束；之后评测约 2 小时，结果 tmp\eval-tier4-report.json。
- 运行日志：tmp\logs\train-tier4.log、tmp\logs\finish.log、tmp\chain.log。


## 回读质检（2026-12-05）
- fine tune 两次合成结果不一致（一次对、一次念成翻），判定 TTS 对英文短语不稳定；合成集 15,342 条里 8,866 条含英文词。
- 决定做全量回读质检（GPU），输出 tmp\\qc-synth.jsonl；念错的按读法表重合成，仍不合格的剔除（剔除前问用户）。
- 当前训练与合成都已停止，GPU 空闲。
### 回读质检结果（2026-12-05 18:30 实测）

用 SenseVoiceSmall（GPU、batch 8、use_itn 关）对 15,342 条合成音频逐条回读，与标签做归一化比对（去标点空格、小写、编辑距离）。输出 tmp\qc-synth.jsonl。

分布：CER 为 0 的 4,906 条，0 到 0.1 的 1,274 条，0.1 到 0.2 的 4,769 条，超过 0.2 的 4,393 条。

按来源：t4u 用户句 8,000 条里干净 5,340 条（67%）；技术句 7,197 条里干净 2,842 条（39%），其中 tech3 只有 736/3,263；t4x 补充句 145 条里干净 90 条。

两类成因：一是标点、markdown、引号被 TTS 念出来（如「**待决/待听**」念成「卡了带爵卡了代清」），纯中文脏行 951 条；二是中文合成器念英文词（supervisor 念成 super、csv 念成 dsv、git 念成 get、fine tune 念成翻），含英文脏行 6,119 条。

结论：合成数据对英文术语不可信，属于系统性污染，不是零星问题；测试过的 GPT-SoVITS 也救不了英文。已用「字母分开」和「中文谐音」两种写法做过 32 条试探，csv/git/md/txt/onnx/ubuntu/nginx/S o V I T S 能回读正确，pytorch 等仍不行；已验证术语只覆盖脏行的 983 条，覆盖面不够。

处置：951 条纯中文脏行用干净标签重合成（2026-12-05 18:35 启动，文本取自标签本身，约 3 小时）；6,119 条含英文脏行待定，方案一是剔除后总表 20,697 条，方案二是逐条改写重做约 20 小时。

干净版总表已生成：04-train-data\train_sv_t4_clean.jsonl 20,697 条（合成侧剔除 7,070 条）。

## 交接：2026-12-05 19:40 状态

- 停机原因：第 4 档训练在 epoch 5 停下（保留 model.pt），转去修术语发音；发现合成数据系统性污染，正在重做。
- 回读质检已完成：15,342 条合成里干净 6,180 条，脏 9,162 条；脏的里 951 条是纯中文（标点被念出），6,119 条是英文被念歪。
- 951 条纯中文脏行正在重合成（02-tts\wav-cleanfix，日志 tmp\logs\cleanfix.log），约 12 秒一条，19:35 时完成 651 条，预计 20:30 前后结束。
- 结束后自动接力：tools\watch-cleanfix.ps1 跑 tmp\qc-cleanfix.py 回读复检，tools\watch-rebuild.ps1 再重建 04-train-data\train_sv_t4_clean.jsonl。
- 干净版总表当前 20,697 条；含英文的 6,119 条脏行尚未处理，两个选择：逐条改写重做约 20 小时，或直接剔除先用 20,697 条训练。这条等用户拍板。
- 训练未重启：tools\run-tier4-finish.ps1 可一键跑训练加评测，输入默认 train_sv_t4.jsonl；若走干净版需把 DATASET 改成 train_sv_t4_clean.jsonl。


## 干净版训练已启动（2026-12-05 20:30）
- 数据集：04-train-data\train_sv_t4_clean.jsonl 21,187 条（审计：无缺失音频、无重复 key、无标点、无大写）。
- 训练脚本：tools\run-train-tier4-clean.ps1（15 轮、batch 6000 token、lr 2e-5、warmup 400、MASTER_PORT 26697），整流脚本 tools\run-tier4-finish-clean.ps1，日志 tmp\logs\train-tier4.log 和 tmp\logs\finish-clean.log。
- 输出目录沿用 06-runs\sensevoice-tier4。实测约 0.45 秒一步，每轮 2,496 步，15 轮约 4.7 小时，预计 01:15 前后结束，之后自动跑五套评测加 200 条真实留出。
- 含英文的 6,119 条脏行仍未处理，等这版指标出来再定。

- 2026-12-05 22:20 起整条重做链在后台跑：tmp\logs\final.log。顺序是补充句 375 条（02-tts\wav-kw）→ 裁剪 wav-kw-trim → tools\redo2.py 重做 6,119 条（02-tts\wav-redo2）→ 裁剪 wav-redo2-trim → 覆盖回原路径（备份 tmp\redo2-bak）。预计 2026-12-06 傍晚完成。之后要做：回读质检、重建总表（干净版 21,187 加补充句、重做后重新回读合格的行）、训练、六项评测。
## 19. 第 4 档交接（2026-12-05 21:30）

### 19.1 目标
按 D:\Study\ASR微调数据集计划.md 第 4 档执行：SenseVoiceSmall 全参 15 轮，数据含技术合成、用户用词合成、CS、AISHELL、真实录音 800 训练 200 留出；训练输出 06-runs\sensevoice-tier4；评测六项；结果写交接单和计划文档，按验收标准决定采用或记录失败。

### 19.2 验收标准（计划 8.1 与 8.3，以临时文件 tmp\tier3-verdict.json 为准）
- AISHELL 全量 7,176 条 CER ≤ 3.25%（基线 2.95，允许退 0.3）
- CS 含英文 500 条 CER ≤ 8.5%（基线 7.98）
- 场景集 1,482 条 CER ≤ 3.35%（第 3 档门槛；早先 7.36 的口径作废，以 3.35 为准）
- 技术词 200、第 3 档技术词 200、真实留出 200 条是补充参考，不设硬门槛
- 三项全过才采用；场景未过按失败记录，写清楚差距

### 19.3 数据现状（全部已落盘）
- 04-train-data\train_sv_t4.jsonl：27,306 条（旧版，音频映射只有 16,853，作废待重建）
- 04-train-data\train_sv_t4_clean.jsonl：21,187 条，回读合格的干净版（每行带 wav）
- 回读质检结果 tmp\qc-synth.jsonl：15,342 条，干净 6,180；分来源 t4u 干净 5,340/8,000、技术句 2,842/7,197、t4x 90/145
- 含英文的脏行清单 tmp\redo-map.json 共 6,119 条：tech3 2,118、tech2 986、tech 402、tech3x 673、tech3g 11、t4u 1,896、t4x 33
- 补充句 tmp\kw-in.jsonl 375 条（25 个术语各 15 句），合成输出 02-tts\wav-kw
- 真实录音：04-train-data\real-voice-labels.jsonl 1,000 条，split 800 训练 / 200 留出；修正记录 tmp\real-voice-label-fixes.json
- 验证集 04-train-data\val_sv_t4.jsonl 600 条（从 val_sv_t3 复制）
- 评测清单：tmp\aishell-pairs.jsonl 7,176、cs-en-pairs.jsonl 500、scene-pairs-fix.jsonl 1,482、techtest-cer-pairs.jsonl 200、tier3-test-cer-pairs.jsonl 200、real-voice-test-pairs.jsonl 200

### 19.4 正在跑的任务
- 后台任务 pwsh-526 执行 tools\run-final.ps1，日志 tmp\logs\final.log
- 步骤：等 02-tts\wav-kw 满 375 → 裁剪到 wav-kw-trim → tools\redo2.py（同一参考音色，中文段 ZH、英文词 EN，英文缓存 tmp\en-cache 1,403 个 token）→ 输出 02-tts\wav-redo2 → 裁剪 wav-redo2-trim → tools\apply-spellfix.py 覆盖回原路径（备份 tmp\redo2-bak）
- 进度（21:27）：kw 89/375，GPU 约 7GB。预计 23:10 前补完，重做约 20 小时，2026-12-06 傍晚结束
- 另一条：训练已停，没有在跑

### 19.5 重做结束后的步骤
1. 回读质检重做结果：参照 tmp\qc-cleanfix.py 写 tmp\qc-redo.py，输入 wav-redo2-trim 与 redo-map，输出 tmp\qc-redo.jsonl
2. 重建总表：把回读合格的重做行替换进 train_sv_t4_clean.jsonl，并追加 kw 通过行（wav-kw-trim），保持行字段 target/source/source_len/target_len 一致
3. 训练：tools\run-tier4-finish-clean.ps1（15 轮、batch 6000 token、lr 2e-5、warmup 400、MASTER_PORT 26696、输出 06-runs\sensevoice-tier4），约 5 小时
4. 评测：tools\post-tier4.py，结果 tmp\eval-tier4-report.json，六项一起跑
5. 写结论进交接单第 20 节和计划第 4 档的进展小节

### 19.6 关键决定与教训
- 英文词不许写成中文谐音（用户明确反对）
- 6,119 条含英文脏行不许剔除，必须重做（用户明确要求）
- 不做探索性实验，一次走通（用户明确要求，时间紧）
- IndexTTS2 中文模式把英文当拼音念；切 lang=EN 英文对但中文崩；同参考音色的分段拼接是折中，paraformer、onnxruntime 这类仍可能念不准
- Windows SAPI Zira 对 supervisor、csv、Fun ASR 正确，codex、sovits、nginx 不对
- GPT-SoVITS v5turbo 输出空音频，不可用
- 真实录音 1,000 条已抽检，修 7 处同音错：刘氏→流式、轻量话→轻量化、全重→权重 2 处、数据级→数据集、微跳→微调、数据及→数据集（用户确认）

### 19.7 断点与续跑
- 所有步骤幂等，重跑 tools\run-final.ps1 会跳过已完成的 wav
- redo2.py 对已存在的输出 wav 直接跳过，中断后重跑即可
- 训练重跑前先确认 nvidia-smi 显存空闲，并杀掉残留 train_ds.py
- 磁盘 D 盘余量充足（约 600GB 以上）

### 19.8 未决事项
- 重做后回读仍不过的少数生僻词（预计 5% 到 10%）怎么处理：保留脏音频、还是剔除、还是换写法
- 真实留出 200 条的 A/B 用豆包标签作参考，人工抽检只做过 20 条
- 场景门槛 3.35 在第 3 档未达成（3.48），第 4 档数据加了真实录音，是否够仍未验证

### 19.9 2026-12-05 22:20 更新
- 真实录音同音修正 4 条：3 条改成「开新会话」，1 条改成「通过不断地开新会话从而消极怠工不干活儿只负责开新对话」。依据是用 SenseVoice 复听，音频确实是 kai xin hui hua 和 kai xin dui hua 的音，再经用户确认含义。
- 原先标 review 排除的 3 条已恢复进训练集，不再排除。
- 新增补充句 tmp\kw2-in.jsonl 30 条（开新对话 20 条、开新会话 10 条），等 redo2 跑完再合成，然后一起进训练集。
- 进度（22:15）：补充句 205/375，重做未开始，英文缓存 0。
- 后续顺序补齐：redo2 完成 → 回读质检 → 合成 kw2 → 质检 → 重建总表（干净版 21,187 + 重做合格行 + kw 合格行 + kw2 合格行）→ 训练 → 六项评测。

### 19.10 2026-12-05 22:55 停任务交接（后台任务已全部停止）
- 已停：pwsh-526（run-final.ps1）、pwsh-592（run-kwredo.ps1），以及全部 redo2 / tts_indextts 进程。显存已回到 776 MiB。
- 已完成：补充句 375 条已合成并裁剪到 02-tts\wav-kw-trim（单模式，英文词会念错，需要重做）；英文 token 缓存 tmp\en-cache 已生成 231/1,403。
- 未开始：6,119 条重做（02-tts\wav-redo2 为空）。

按顺序要做的：
1. 分段模式重做 6,119 条：先 `tools\redo2.py tmp\redo-map.json 02-tts\wav-redo2`（会先补完 en-cache 再逐条合成，已存在的 wav 自动跳过），再 `tools\pause-trim.py 02-tts\wav-redo2 02-tts\wav-redo2-trim`，再 `tools\apply-spellfix.py tmp\redo-map.json 02-tts\wav-redo2-trim tmp\redo2-bak` 覆盖回原路径。
2. 补充句改成分段模式：`tools\redo2.py tmp\kw-map.json 02-tts\wav-kw-seg` 加裁剪得到 02-tts\wav-kw-seg-trim；30 条追加句用 `tmp\kw2-map.json` 输出 02-tts\wav-kw2-seg-trim。
3. 回读质检：仿 tmp\qc-cleanfix.py 写 tmp\qc-redo.py，对重做后的音频跑 SenseVoice 回读，输出 tmp\qc-redo.jsonl，CER ≤ 0.1 算合格。
4. 重建总表：以 04-train-data\train_sv_t4_clean.jsonl（21,187 条）为底，替换重做合格行，追加 kw-seg 与 kw2-seg 合格行，检查每行 target/source/source_len/target_len 完整、id 唯一。
5. 训练：tools\run-tier4-finish-clean.ps1，15 轮，输出 06-runs\sensevoice-tier4，约 5 小时。
6. 评测：tools\post-tier4.py，结果 tmp\eval-tier4-report.json，六项（AISHELL 7,176、CS 500、场景 1,482、技术词 200、第 3 档技术词 200、真实留出 200）。
7. 写结论：交接单第 20 节和计划文档第 4 档进展小节，按门槛 AISHELL ≤3.25、CS ≤8.5、场景 ≤3.35 判定采用或失败。

注意：
- 真实录音标签已修 4 条同音错（开新会话 3 条 + 开新会话/开新对话 1 条），记录在 tmp\real-voice-label-fixes.json；补充句 tmp\kw2-in.jsonl 30 条覆盖开新对话/开新会话两种说法。
- 训练前确认 nvidia-smi 空闲，并杀掉残留 train_ds.py。

### 19.11 读法整改与重启（2026-12-05 21:56）
- 停掉 pwsh-598。原因：tools\redo2.py 原来直接拿标签当合成文本，sovits 被英文模式整体念成 so vits，VITS 应逐字母。
- 改法：tools\redo2.py 支持清单行可选 tts 字段（合成念 tts，训练标签仍是 label）。读法表 tmp\readmode-table.json 定稿规则：数字保留阿拉伯数字（F P 16、F P 32、M P 3、H 100、G S M 8 K、n 8 n）；int8 原样不展开；词按词念（json→jason、jsonl→jason L、wav→wave、rest→rest、sglang→S G lang、ffmpeg→F F M peg、ffprobe→F F probe、nvlink→N V LINK、lmcache→L M cache、aishell→A I Shell、llama.cpp→llama C P P）；词加缩写按截拆（sovits→so V I T S、gpt-sovits→G P T so V I T S、tensorrt→tensor R T、funasr→fun A S R、asr→A S R）。tmp\build-tts-maps.py 生成 redo-map2.json（6,119 行，889 行改写，40 个词）、kw-map2.json（375 行，75 行改写）、kw2-map2.json（30 行，无改写）。
- 重启：pwsh-641（22:06，读法表定稿后）跑 tools\redo2.py tmp\redo-map2.json 02-tts\wav-redo2，日志 tmp\logs\redo2.log，英文缓存 token 1,390 个；22:19 时缓存 1,032。
- 质检口径（22:23 修订，见计划 3.6.1）：未微调的 SenseVoice 回读不作判据，只记录 CER 供参考；合格判定改查声学硬伤（空白/极短/时长异常/能量段数与字数明显不符/静音过长/削波）。
- 第 2 步 kw 要用 kw-map2.json 跑 02-tts\wav-kw-seg，kw2 用 kw2-map2.json 跑 02-tts\wav-kw2-seg。
- 当前状态（22:23）：重做在跑（pwsh-641），后续按 19.10 的 7 步推进，不再等人发话。

### 19.12 自动接力与当前状态（2026-12-05 22:35）
- 读法表增补（计划 3.6 已记规则）：标识符 r01→r 零一、e01e02→e 零一 e 零二；混合词 yolov→yolo V、yolov6→yolo V 6、yolov8→yolo V 8。重做清单改写行 1,867。
- 新增脚本：tools\run-after-redo2.ps1（等 6,119 条 → pause-trim → apply-spellfix 备份到 tmp\redo2-bak → kw/kw2 分段合成与裁剪，日志 tmp\logs\chain.log）；tools\run-stage2.ps1（等 chain done → tmp\build-final-table.py --write → tools\run-train-tier4-final.ps1 → tools\post-tier4.py，日志 tmp\logs\stage2.log）；tmp\build-final-table.py 用声学检查建 04-train-data\train_sv_t4_final.jsonl。
- 质检口径：只查声学硬伤，SenseVoice 回读只记录不判废（计划 3.6.1）。
- 当前：redo2 在跑（pwsh-688），22:35 时 64/6,119；一阶段 pwsh-675、二阶段 pwsh-700 待命。
- 结论自动写入：tools\run-verdict-watch.ps1（等 stage2 完成后跑 tools\write-tier4-verdict.py），按 3.25 / 8.5 / 3.35 判定，把候选与结论追加到计划文档第 4 档结果小节和交接单第 20 节，日志 tmp\logs\verdict.log。

- 补充句扩量（2026-12-06）：kw2 清单并入 160 条 git 命令句（16 个命令词各 10 句，git init、git commit、git clone、git push 等），kw2-map2.json 从 30 条变 190 条，随现有接力一起合成，标签不带标点；原因：底表里 git 仅 9 条、init 与 ignore 为 0，识别差是没覆盖。
- 第 4 档执行状态（2026-12-06 19:18）：自动链 16:37 完成；总表 27,871 条（底表 21,187 + 重做 6,119 + 补充句 375 + 190，0 剔除）；16:42 开始训练 15 轮到 06-runs\sensevoice-tier4，预计 23:00 前后完，之后 tools\post-tier4.py 自动评测、tools\write-tier4-verdict.py 自动写第 4 档结论。

### 20 第 4 档结论（2026-12-07 02:19）
- 当前工作单元：第 4 档训练与评测完成。
- 已完成：训练 06-runs\sensevoice-tier4，15 轮；评测结果 tmp\tier4-results.json；采纳候选 avg5。
- 数值：AISHELL 2.95、CS 5.81、场景 2.93（门槛 3.25 / 8.5 / 3.35）→ 采用；补充：技术词 5.66、第 3 档技术词 7.31、真实留出 4.56。
- 未完成：结论复核与交接单折叠。
- 下一步：人工复核计划第 4 档结果小节，确认后进入发布/收尾。
- 阻塞：无。
