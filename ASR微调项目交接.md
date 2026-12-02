# ASR 微调项目交接单

最近更新：2026-12-02 09:15。用途：换新对话时读这一份就能接上。
规则只写在计划文档 `D:\Study\ASR微调数据集计划.md`（第 12 节定文档职责），本文件只记进度、产物、证据、下一步、阻塞、后台任务账本指针。
决策一律以计划文档为准，本文件不列决策；接续会话时先读本文件，再读计划文档。

## 1. 当前工作单元

第 2 档 sensevoice-11 已训完（15 轮，16:01 结束，退出码 0，06-runs\sensevoice-11 有 15 个 epoch 权重）。混合子集打分（tmp\scan-sv11-mixed.json）显示 CS 严重过拟合：ep1 9.19%、ep4 11.73%、ep15 16.08%，越训越差；场景各轮在 9.89% 到 10.82% 之间，没有改善；AISHELL 稳定 2.39% 到 2.58%。按打分选了 ep1 单轮、前 3/前 5/前 10 平均（都是前几轮）。四候选的三套全量正在两条链并行跑：job pwsh-560（sv11-single、sv11-avg5）、pwsh-561（sv11-avg3、sv11-avg10），各 6 进程。任务链 pwsh-502 轮询补合成进度，满 2102 条后先做停顿整理（tools\pause-trim.py，首尾留 0.15 秒、段内超 0.7 秒压到 0.35 秒，输出 02-tts\wav-index-fill-trim），再跑五项质检（四项超标即 QC-FAIL；识别回检 100 条 CER 超 15% 即 CER-FAIL，均不开训），过了才跑 build-tier2-v5.py、build-sv-jsonl6.py 和 run-train-tier2d.ps1（sensevoice-11）；进度停滞 20 分钟打 STALLED 退出。教训：质检必须在停顿整理之后跑，未整理的 index 音频长静音不合格率 19.7%，整理后才是计划口径。v4 数据与已作废的 sensevoice-10 训练保留为证据。

补合成于 2026-12-02 13:54 完成（2102 条，两个进程合计约 3 小时）。停顿整理后质检：n=2102，时长不合格 1.62%、长静音 0.1%、空音频 0、削波 0；识别回检 100 条 CER 6.95%，全过。重装时发现合成句清单有重复：train-manifest.jsonl（2000 条）的 id 与 train2-manifest.jsonl（3877 条）完全重叠，导致同一句子两套 index 音频、531 个重复 id、总行数少 53 条。已在 build-tier2-v5.py 里按 id 去重（优先 wav-train2 那批），重装后 12000 条、train 11400（synth 4000 / read 4000 / cs 3400）、val 600、无重复、无交集。训练 sensevoice-11 开跑（job pwsh-530），后台链 pwsh-541 会等训练结束（train_ds 进程退出且 sensevoice-11 有 15 个 model.pt.ep*）后自动跑 run-sv11.ps1（混合子集打分、选候选、生成平均）+ 四个候选的 eval-candidate2 三套全量，最后打 SV11-EVAL-DONE。

## 2. 已完成

1. 第 2 档数据：04-train-data\train_sv6.jsonl 11400 行 / val_sv6.jsonl 600 行；池 12000 = 合成 4200 / CS 3600 / AISHELL 朗读 4200，验证集三类各 200；技术词 8 个核心词不同句子数 54 到 115，均过 40。
2. 第 2 档训练：06-runs\sensevoice-9，15 epoch，产 model.pt.ep1 到 ep15；日志 tmp\logs\train-sensevoice-9.log。
3. 四候选全量（sherpa int8）：AISHELL 2.75% 到 2.76%（过）、CS 9.54% 到 9.85%（线 8.5 未过）、场景 9.24% 到 9.38%（线 7.36 未过）。结果 tmp\sherpa-{aishell,cs,scene}-{single4,avg3,avg5,avg10}.json；混合子集打分 tmp\scan-sv9-mixed.json。
4. 基线复现：CS 7.98%（tmp\base-cs.json）、场景 10.51%（tmp\base-scene.json），与计划 8.1 表一致。第 1 档模型复测 CS 9.94%、场景 8.98%（tmp\sv6-cs.json、tmp\sv6-scene.json），与 E2 一致。
5. 归因证据：场景集按引擎拆，indexTTS 半集 3.73%（基线 4.64%）、GPT-SoVITS 半集 14.89%（基线 16.52%）；GPT-SoVITS 提示文本与参考音频不符，修正后单条从 40% 错误降到 0（实验目录 .dsh-scratch\resynth、resynth-fixed）。CS 纯英文句 8.62% 退到 11.05%，中英混合句 6.70% 降到 5.78%。
6. 计划文档修订 8 处（2026-12-02，用户定）：训练测试必须隔离（删原「不做训练测试隔离」）；GPT-SoVITS 提示文本统一为「我我这台机器的显卡是四零七零钛 super 十六 g 显存」、切分方法 cut0 改 cut5；bf16 降为单独实验、fp32 为基准；validate 改为按每 epoch 步数取（每轮 1 到 2 次）；新增合成音频识别回检（15% 线）；新增续训陷阱（重跑前删 model.pt*）；评测结果文件命名加前缀；附录补 E8。check-plan.js 与 check-term-list.js 均退出码 0。

## 3.0 第 3 档开工前的两个阻塞（2026-12-02 17:10）

1. 计划第 3 档写的是合成 12000 + CS 真实 8000，不含 AISHELL 朗读；但计划第 1 档自己记的对照组：只放合成+CS、不放朗读时 AISHELL 退化到 4.05%，而门槛是 3.25%。照原样建，AISHELL 这条很可能先挂。
2. 新句子实测远远不够 7800 条：原始转写去重后 17274 条，其中约 7200 条已被第 1、2 档和测试集用掉。去掉已用句后严格清洗候选 6061 条，按 3-gram Jaccard 0.7 去重只剩 1795 条，放宽到 0.9 也只有 1861 条。也就是说语料高度重复，真正能用的新句约 1800 条，离 7800 差约 6000 条。第 3 档按计划凑不齐合成 12000 条。
以上两条需要用户定：配比照计划还是加朗读；差的 660 条用重复补齐还是再放宽清洗。

## 3.1 第 2 档 v5 数据的新发现（2026-12-02）

- 合成音频全部换成 indexTTS、CS 英文浓度对齐测试后，CS 子集误差随 epoch 单调变差（9.19 到 16.08），说明这版数据在 CS 上过拟合，不是学不够。
- 场景子集没有改善（9.89 到 10.82），比 v3 数据的 9.24 还差；测试集场景半集是 GPT 音频，训练侧现在完全没有 GPT 音频，声音分布对不上。
- 四候选三套全量结果（2026-12-02 17:00，sherpa int8）：single 2.86 / 9.76 / 9.65；avg3 2.80 / 10.23 / 9.52；avg5 2.77 / 10.73 / 9.39；avg10 2.76 / 11.61 / 9.18（顺序 AISHELL / CS / 场景）。对照门槛 3.25 / 8.5 / 7.36：四组都只有 AISHELL 过线，CS 差 1.26 到 3.11 个点，场景差 1.82 到 2.29 个点。
- 与上一版 v3（sensevoice-9）比：v3 是 2.75 到 2.76 / 9.54 到 9.85 / 9.24 到 9.38。v5 的 CS 更差（最好 9.76 对 9.54），场景只有 avg10 的 9.18 略好于 v3 的 9.24，AISHELL 略差。结论：换成全 index 合成 + CS 英文对齐，没有解决 CS 和场景两条线。
- 计划 8.3 判定：AISHELL 过；场景降幅不到 30%（数据没覆盖痛点）；CS 超 8.5（中英混说退化）。属于数据覆盖问题，按第 5 节应进第 3 档（20000 条：合成 12000 + 真实 8000），进之前需用户确认成本。

## 3. 未完成

1. 第 2 档修正方案未定：是否按修正后的提示文本重新合成 GPT-SoVITS 训练音频（约 2011 条）、是否调整 CS 选句（英文优先）、是否重训。
2. 场景集 GPT-SoVITS 半集的测试音频是否重做，涉及基线 10.51 是否要重测，未定。
3. 参考音频修剪实验（2026-12-02）：ref-clean.wav 开头 1.27 秒是静音加口吃「我我」，已切出 ref-clean-trim.wav（6.73 秒，从「我这台机器」开始，识别核对无重复、主语保留）。50 条 A/B 用基线模型测：旧音频 16.4%、修剪参考重合成 21.2%、原参考重合成 27.3%，重新合成不占优。样本目录 asr-finetune\tmp\ab-audio（old- 与 trim- 成对）。
4. TTS 参数实验（2026-12-02，tmp\tts-param-test）：同样 10 条句子，旧音频 11.2% 识别错误率，重新合成（速度 1.0）26.2%，速度 0.85 27.8%，转写首字重复 0 条。结论：不再重新合成，训练继续用现有音频；计划里的提示文本修正只作为以后新合成时的规则。
4. CS 英文浓度摸底：测试 500 条平均每条 3.36 个英文词、拉丁字占比 0.72；现训练 CS 3400 条平均 1.43 个词、占比 0.33。全池尚未用的 25239 条里，拉丁占比 ≥0.6 的有 8099 条，够按测试分布挑 3600 条。

## 4. 下一步

失败报告已整理：D:\Study\ASR失败报告-20261202.md（含两版数据、训练、四组候选三套 CER、失败原因、第 3 档可行性实测、证据路径）。等用户定：改配比走第 3 档、还是停。

等 pwsh-473 补合成完成（每天看一眼 wav 数与 meta 行数），跑 build-tier2-v5.py 重装数据与 train_sv6/val_sv6，再写 run-train-tier2d.ps1 开训（sensevoice-11），之后按 7.2 选权重、跑三套全量。

## 4.1 诊断实验（2026-12-02 17:30 起）

为判断 CS 退化是不是合成数据造成的，跑一版纯真实数据训练：train_sv7.jsonl 7400 条（CS 3400 + 朗读 4000）、val_sv7.jsonl 400 条，参数同第 2 档，输出 06-runs\sensevoice-12（job pwsh-592），validate_interval 800。训练结束后 pwsh-593 自动评 ep5 与 ep15 三套全量，结果打 SV12-EVAL-DONE。这只是诊断，不改变验收标准。

## 5. 阻塞

等用户决策，不是技术阻塞。

## 6. 后台任务账本与版本库

- 账本：D:\Study\asr-finetune\tmp\jobs-ledger.jsonl。
- 版本库：D:\Study 已 git init（12675e7 起）。跟踪计划/方案/交接/术语/评测文档、INDEX、asr-finetune 下 tools、01-sentences、03-cs-dialogue、03-aishell-read、04-train-data、05-test 清单；06-runs、02-tts、tmp、asr-test 语料不跟踪。改脚本或装配前后各提交一次。

## 7. 权重保留与清理清单（2026-12-02 记录，尚未执行，删前需用户点头）

### 保留清单

1. sensevoice-11（正在训练）：第 2 档新数据训练，全部 epoch 权重保留到评测和验收记录完。
2. sensevoice-6 与 sensevoice-6-sherpa（3.5GB + 1.1GB）：第 1 档回退模型，计划 7.2.7 点名保留。
3. sensevoice-7 的 ep3、ep5、ep6 三个原始权重（各 2.62GB）：第 1 档采用的前三平均由它们生成。
4. sensevoice-7-avg3-sherpa（1.1GB）：第 1 档采用模型的 sherpa int8。
5. single4-sherpa、avg3-sherpa、avg5-sherpa、avg10-sherpa（各 1.1GB）：第 2 档四候选的 int8 产物，E8 结果引用它们。
6. tmp 下全部评测结果 JSON 与日志。

### 清理清单（合计约 278GB）

1. sensevoice-7 除 ep3、ep5、ep6 外的 28 个 model.pt* 文件（model.pt、ep0.200、ep1、ep1.200、ep2、ep2.200、ep4、ep4.200、ep7 到 ep15 及其 .200）约 73.4GB。
2. sensevoice-7-ep5、sensevoice-7-ep11、sensevoice-7-ep13、sensevoice-7-ep15 四个目录（各 3.5GB）约 14GB。
3. sensevoice-8 整个目录 41.9GB：最早那版第 2 档训练，数据是 train_sv5，早已停用。
4. sensevoice-9 整个目录 120.3GB：v3 数据第 2 档训练，四候选结果已写进计划 E8。
5. sensevoice-10 整个目录 28.8GB：v4 数据训练，未完成即作废。
6. 中间暂存 ._mixed_stage、._scan_stage、._scan_stage2（共约 7.8GB）：混合子集和扫描用的临时 stage。

### 暂缓项

- ._avg_avg3、._avg_avg5、._avg_avg10、._avg_single4（共约 14GB）暂不删：等第 2 档最终采用哪一版确定后再处理，否则候选平均模型无法复现。

## 8. 目标

持久目标：goal-05e8bfbd-4b39-437f-b166-ed0c311eebef，上限 300 轮。完成只认计划 8.1 三套验收全过。
