# ASR 微调项目交接单

最近更新：2026-12-02 09:15。用途：换新对话时读这一份就能接上。
规则只写在计划文档 `D:\Study\ASR微调数据集计划.md`（第 12 节定文档职责），本文件只记进度、产物、证据、下一步、阻塞、后台任务账本指针。
决策一律以计划文档为准，本文件不列决策；接续会话时先读本文件，再读计划文档。

## 1. 当前工作单元

第 2 档评测已完成并判定未过：AISHELL 过线，CS 与场景两条未过（详见计划附录 E8 与本单第 2 节）。计划文档已按用户 2026-12-02 的决定修订完毕（训练测试隔离、TTS 提示文本、训练参数冲突、识别回检、续训陷阱、结果命名）。现在停在这里，等用户定第 2 档怎么修（重新合成音频重训、还是别的方式），再动手。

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

## 4. 下一步

等用户定第 2 档修正方案；方案定了再重做数据与训练，其余按计划 5、7.2、8 执行。

## 5. 阻塞

等用户决策，不是技术阻塞。

## 6. 后台任务账本与版本库

- 账本：D:\Study\asr-finetune\tmp\jobs-ledger.jsonl。
- 版本库：D:\Study 已 git init（12675e7 起）。跟踪计划/方案/交接/术语/评测文档、INDEX、asr-finetune 下 tools、01-sentences、03-cs-dialogue、03-aishell-read、04-train-data、05-test 清单；06-runs、02-tts、tmp、asr-test 语料不跟踪。改脚本或装配前后各提交一次。

## 7. 目标

持久目标：goal-05e8bfbd-4b39-437f-b166-ed0c311eebef，上限 300 轮。完成只认计划 8.1 三套验收全过。
