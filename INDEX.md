# D:\Study 工作区索引

> 分层披露的第二层：一行一条，只给"是什么 + 什么时候读"，不复制正文。
> 需要细节时按路径去读第三、四层。

更新：2026-10-24

---

## 一、求职主线（最常用）

| 文件 | 是什么 | 什么时候读 |
|---|---|---|
| `BOSS_AI_Agent_完整档案_20261023.md` | 316 家深圳 AI 岗位完整档案：公司、规模、岗位、薪资、JD 全文、福利、联系人、地址、原始链接 | 投递前查某家公司的岗位详情 |
| `BOSS_不足与匹配度分析_20261024.md` | 三部分：307 份 JD 的要求全景（按主题去重）、不足清单（附 JD 原文证据）、316 家匹配度排序；另有「目标公司专项 · 未来求索（PMAOS）AI Agent」一节 | 改简历、准备面试、挑投递目标 |
| `李宗哲简历.docx` / `.pdf` | 当前简历（3.5 年、语音链路、大模型应用） | 改简历时 |
| `_backup_20261021\` | 改简历前的旧版（用户要求永久保留，别再问） | 需要对比旧版时 |
| `李宗哲_能力象限与工作边界.md` | 自己划的能力边界和象限 | 判断某个岗位算不算对口 |
| `悟空信息-AI-Agent-面试准备\` | 深圳市悟空信息「AI Agent 开发工程师（25-45K）」专项：JD 拆解 + 62 道题答案 + HR 初筛话术 + 3 个真实 Agent 项目实战卡 + 60 分钟模拟面试脚本 | 面试前 3 天集中过；HR 来消息先看 08 |
| \`项目经历核实-20261126.md\` | Q-Agent 系列 7 个仓库的 git 作者统计：本人 11 次提交明细、哪些能讲哪些不能讲 | 写简历、准备面试追问前 |

## 二、数据文件（第四层，只在核对时读）

| 文件 | 是什么 |
|---|---|
| `_boss_data\merged.json` | 316 家合并后的结构化数据（字段最全） |
| `_boss_data\dom_details.json` | 290 家详情页原抓数据（JD、福利、地址） |
| `_boss_data\dom_contacts.json` | 290 家招聘联系人（姓名、职位） |
| `_boss_data\boss_all.json` | 早期 CUA 批 198 家（联系人最全） |
| `_boss_data\scored.json` | 316 家匹配度打分结果 |
| `_boss_data\jd_sentences.json` | 307 份 JD 按主题拆句去重后的原文库 |
| `_boss_data\*.mjs` | 采集脚本（CDP 通道，见下） |

## 三、技术文档（`doc\` 目录，第三层按需读）

| 文件 | 是什么 | 什么时候读 |
|---|---|---|
| `doc\Agent学习与项目地图-2026.md` | Agent 学习路径与项目地图 | 规划补技能路线 |
| `doc\Agent生态调研合订本-2026.md` | Agent 生态合订调研 | 了解框架选型 |
| `doc\有限状态机与Agent-Loop完整说明.md` | FSM 与 Agent 循环原理 | 补 Agent 编排 |
| `doc\企业智能体Harness-Hooks完整说明.md` | Harness 与 hooks 机制 | 做工具调用时 |
| `doc\Q-Agent-HKZY完整学习手册.md` | 之前的 Q-Agent 项目手册 | 回顾老项目 |
| `doc\qwen-audio-agent能力与全双工原理.md` | 全双工语音 agent 原理 | 语音闭环设计 |
| `doc\RTX3070Ti-8GB-Ollama可用开源模型清单.md` | 本机可跑的模型清单 | 本地实验选模型 |
| `doc\Phil-Agent双岗路线图与改进计划.md` | 双岗路线图 | 职业路径参考 |
| `doc\OntologyDrivenSmartCampusAdvisor-项目完整说明.md` | 老项目说明 | 需要写项目经历时 |
| `doc\OpenCode功能清单.md` | OpenCode 功能梳理 | 工具选型 |

## 四、其他技术文档（根目录）

| 文件 | 是什么 |
|---|---|
| `ASR优化与预热方案.md` | ASR 预热与优化方案（43KB，技术沉淀） |
| `TTS模型评估报告.md` | TTS 引擎/模型评估 |
| `上下文与记忆管理调研报告.md` | 记忆方案调研（Honcho/Mem0/Zep 等） |
| `QAgent-HKZY_开源借鉴与技术溯源_v1.0.md` | Q-Agent 技术溯源 |
| `Agent平台对比_Devin_vs_DSH_v1.md` | 平台对比 |
| `karpathy-llm-wiki.md` | Karpathy LLM 知识整理 |
| `语音丢字事件_证据存档.md` | 语音丢字问题取证 |

## 五、技能（第三层，用 `skill` 工具加载）

- `dsh-restart` — 重启 DSH（外部助手 + WMI，唯一方式）
- `engineering-standards` — 工程标准与自检
- `voice-dict` — 语音识别纠错词表维护
- `grilling` — 方案拷问（一次一个问题）
- `unslop` — 去 AI 味
- `automate-me` — 把习惯固化成技能
- `growth-vs-generated` — 区分 AI 生成与本人产出
- `sleep-after-task` — 等任务完成后睡眠
- `diagnose-windows-sandbox-acl` — Windows 沙箱 ACL 排障

## 六、采集通道（复用模板）

CDP 方案（已验证，比 CUA 稳）：
1. Edge 带 `--remote-debugging-port=9222`、`--user-data-dir` 指向原 profile 启动
2. Node 脚本连 `http://127.0.0.1:9222/json/list` 拿 webSocketDebuggerUrl
3. `Page.navigate` 导航，`Runtime.evaluate` 抓 DOM
4. 限速：详情每 5 条停 20 秒、联系人每 10 条停 30 秒，每批 40 条，触发验证立即停
5. 触发极验需要人工点一次

脚本：`_boss_data\domScan.mjs`（扫关键词）、`domDetail.mjs`（抓详情）、`domContact.mjs`（抓联系人）

## 七、大目录（用户要求保留，别删）

| 目录 | 大小 | 是什么 |
|---|---|---|
| `asr-test` | 26.5GB | FunASR 测试与多份模型副本 |
| `work` | 12.4GB | 项目源码（Q-Agent、MM-RAG、moduoduo-voice 等） |
| `dsh-asr-pyenv` | 7.8GB | ASR Python 环境 |
| `tts-samples` | 7.2GB | TTS 模型与样本 |
| `gre-app` | 3.7GB | GRE 应用源码与构建产物 |
| `dsh-voice-mode-pyenv` | 3.0GB | 语音插件 Python 环境 |
| `deepseek-harness` | 2.1GB | DSH 源码克隆 |
| 其余 80+ git 克隆 | — | 调研用的开源项目 |

## 八、硬约束（第一层，每次都要遵守）

1. 不改 DSH 平台核心代码，能力放插件层
2. 只做被要求的范围，不顺手加功能
3. **没验证的结论不说；结论附可复核证据**
4. 一次只给一个方案；被否过的不再提
5. 被问机制要讲到实现层，不确定就说不确定
6. 发布、推送、删除、重启等不可逆动作，先得到明确同意
7. **凡版本、价格、谁强谁弱、支持与否，必须先查再答；查不到就说不知道**
8. **回答里的数字必须能指出出处（文件 / 命令输出 / 网页）**

## 九、已知坑

- BOSS 薪资数字用私有字体混淆，文本抓取是乱码，只能截图识别
- 招聘联系人只有姓氏（张女士），全名不露
- BOSS wapi 接口只有浏览器上下文能调，node 直连报 code 37，高频报 code 35（IP 封禁），连续 290 次导航触发账号级极验
- CUA 点浏览器依赖前台锁，- 优先用 CDP 通道
- 简历竞争力诊断-20261126.md — 简历五大硬伤与改进方向（依据 JD 库 717 条 + 简历全文）
