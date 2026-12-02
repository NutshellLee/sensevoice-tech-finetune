# ASR 微调项目交接单

最近更新：2026-12-02 09:15。用途：换新对话时读这一份就能接上。
规则只写在计划文档 `D:\Study\ASR微调数据集计划.md`（第 12 节定文档职责），本文件只记进度、产物、证据、下一步、阻塞、后台任务账本指针。
决策一律以计划文档为准，本文件不列决策；接续会话时先读本文件，再读计划文档。

## 1. 当前工作单元

第 2 档按计划 8.3.4 重训中：数据重装为 v4（只改 CS 选句，合成与朗读不动），CS 3600 条按测试集 500 条的拉丁字占比分布分桶抽样，英文浓度对齐测试（训练 99.5% 含英文、拉丁占比 0.721，测试 0.72）。训练跑 06-runs\sensevoice-10，job pwsh-429，2026-12-02 09:52 开跑，每 epoch 1229 步，validate_interval 1176，日志 tmp\logs\train-sensevoice-10.log。旧数据备份 04-train-data\train2-v3.jsonl、val2-v3.jsonl。

## 2. 已完成

1. 第 2 档数据：04-train-data\train_sv6.jsonl 11400 行 / val_sv6.jsonl 600 行；池 12000 = 合成 4200 / CS 3600 / AISHELL 朗读 4200，验证集三类各 200；技术词 8 个核心词不同句子数 54 到 115，均过 40。
2. 第 2 档训练：06-runs\sensevoice-9，15 epoch，产 model.pt.ep1 到 ep15；日志 tmp\logs\train-sensevoice-9.log。
3. 四候选全量（sherpa int8）：AISHELL 2.75% 到 2.76%（过）、CS 9.54% 到 9.85%（线 8.5 未过）、场景 9.24% 到 9.38%（线 7.36 未过）。结果 tmp\sherpa-{aishell,cs,scene}-{single4,avg3,avg5,avg10}.json；混合子集打分 tmp\scan-sv9-mixed.json。
4. 基线复现：CS 7.98%（tmp\base-cs.json）、场景 10.51%（tmp\base-scene.json），与计划 8.1 表一致。第 1 档模型复测 CS 9.94%、场景 8.98%（tmp\sv6-cs.json、tmp\sv6-scene.json），与 E2 一致。
5. 归因证据：场景集按引擎拆，indexTTS 半集 3.73%（基线 4.64%）、GPT-SoVITS 半集 14.89%（基线 16.52%）；GPT-SoVITS 提示文本与参考音频不符，修正后单条从 40% 错误降到 0（实验目录 .dsh-scratch\resynth、resynth-fixed）。CS 纯英文句 8.62% 退到 11.05%，中英混合句 6.70% 降到 5.78%。
6. 计划文档修订 8 处（2026-12-02，用户定）：训练测试必须隔离（删原「不做训练测试隔离」）；GPT-SoVITS 提示文本统一为「我我这台机器的显卡是四零七零钛 super 十六 g 显存」、切分方法 cut0 改 cut5；bf16 降为单独实验、fp32 为基准；validate 改为按每 epoch 步数取（每轮 1 到 2 次）；新增合成音频识别回检（15% 线）；新增续训陷阱（重跑前删 model.pt*）；评测结果文件命名加前缀；附录补 E8。check-plan.js 与 check-term-list.js 均退出码 0。

## 3. 未完成

1. 第 2 档修正方案未定：是否按修正后的提示文本重新合成 GPT-SoVITS 训练音频（约 2011 条）、是否调整 CS 选句（英文优先）、是否重训。
2. 场景集 GPT-SoVITS 半集的测试音频是否重做，涉及基线 10.51 是否要重测，未定。
3. 参考音频修剪实验（2026-12-02）：ref-clean.wav 开头 1.27 秒是静音加口吃「我我」，已切出 ref-clean-trim.wav（6.73 秒，从「我这台机器」开始，识别核对无重复、主语保留）。50 条 A/B 用基线模型测：旧音频 16.4%、修剪参考重合成 21.2%、原参考重合成 27.3%，重新合成不占优。样本目录 asr-finetune\tmp\ab-audio（old- 与 trim- 成对）。
4. TTS 参数实验（2026-12-02，tmp\tts-param-test）：同样 10 条句子，旧音频 11.2% 识别错误率，重新合成（速度 1.0）26.2%，速度 0.85 27.8%，转写首字重复 0 条。结论：不再重新合成，训练继续用现有音频；计划里的提示文本修正只作为以后新合成时的规则。
4. CS 英文浓度摸底：测试 500 条平均每条 3.36 个英文词、拉丁字占比 0.72；现训练 CS 3400 条平均 1.43 个词、占比 0.33。全池尚未用的 25239 条里，拉丁占比 ≥0.6 的有 8099 条，够按测试分布挑 3600 条。

## 4. 下一步

等 pwsh-429 训练结束，按计划 7.2 用混合子集给 15 个 checkpoint 打分，选候选转 sherpa int8 跑三套全量，按 8.1 判。

## 5. 阻塞

等用户决策，不是技术阻塞。

## 6. 后台任务账本与版本库

- 账本：D:\Study\asr-finetune\tmp\jobs-ledger.jsonl。
- 版本库：D:\Study 已 git init（12675e7 起）。跟踪计划/方案/交接/术语/评测文档、INDEX、asr-finetune 下 tools、01-sentences、03-cs-dialogue、03-aishell-read、04-train-data、05-test 清单；06-runs、02-tts、tmp、asr-test 语料不跟踪。改脚本或装配前后各提交一次。

## 7. 目标

持久目标：goal-05e8bfbd-4b39-437f-b166-ed0c311eebef，上限 300 轮。完成只认计划 8.1 三套验收全过。
