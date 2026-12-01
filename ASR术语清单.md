# ASR 术语清单（待用户筛选）

数据来源三块：从 3550 个会话里提出你本人说过的词（括号里是跨多少个会话出现）、从 D:\\Study 本地 144 个目录里挑的开源项目、市面上的知名项目。

标记说明：**[实测]** = 54 条真实录音核对里确实被识别错过；**[原话]** = 你的会话原话里出现过；**[补]** = 常见术语补充，会话里没直接出现但很可能说。

---

本文件由 D:\Study\asr-test\check-term-list.js 机器校验：禁止出现念法、读音、谐音类备注。校验不过即视为不合规。

## 1. 语音音频

[原话] TTS(60)、MP3(47)、WAV(43)、ffprobe(27)、ffmpeg(22)、ASR(21)、voice(14)、whisper(3)、VAD(1)

[实测] SenseVoice、Paraformer、sherpa-onnx、int8

[补] 采样率、信噪比、回声消除、端点检测、声学模型、语言模型、声纹、基频、梅尔频谱、帧移、窗长、重采样、降噪、混响、音量归一化、时间戳、说话人分离、热词、上下文偏置、语音活动检测、非自回归、自回归、编码器、解码器、束搜索、贪心解码、对数似然、注意力掩码

## 2. 模型训练

[原话] llama(97)、LoRA(87)、loss(65)、PPO(62)、SFT(61)、RLHF(61)、DPO(59)、KL(57)、sigmoid(50)、layernorm(49)、dropout(45)、GRPO(43)、Adam(43)、logits(41)、BERT(39)、PyTorch(33)、batch(31)、TRL(27)、QLoRA(24)、AdamW(22)、attention(21)、tokenizer(19)、pairwise(18)、embedding(17)、epoch(15)、lr(14)、DeepSpeed(13)、warmup(13)、PPOTrainer(12)、gradnorm(12)、preference(9)、DPOTrainer(9)、gradscaler(9)、batchnorm(9)、checkpoint(7)、gradient(6)、SFTTrainer(5)

[补] 微调、预训练、蒸馏、量化、剪枝、过拟合、欠拟合、收敛、发散、梯度消失、梯度爆炸、学习率调度、余弦退火、早停、正则化、权重衰减、混合精度、分布式训练、数据并行、模型并行、张量并行、流水线并行、显存占用、通信开销、checkpoint 恢复、随机种子、超参数、消融实验

## 3. 推理量化

[原话] fp16(40)、KV(32)、fp32(30)、vLLM(25)、cache(18)、fp8(18)、GPTQ(18)、AWQ(18)、int8(13)、kvcache(8)、TensorRT(5)、SGLang(5)、ONNX(4)

[补] 量化、反量化、权重压缩、显存带宽、批处理、连续批处理、投机解码、前缀缓存、页面调度、延迟、吞吐、首 token 延迟、预填充、解码阶段、算子融合、图优化、动态 shape、静态 shape

## 4. 开发工程

[原话] TSV(61)、JSON(46)、PowerShell(39)、Node(34)、markdown(24)、CLI(21)、API(21)、GitHub(18)、Python(17)、OpenCode(13)、JSONL(12)、REST(12)、MCP(12)、Codex(10)、npm(6)、Git(6)、SQL(5)、Docker(5)、Cursor(5)、TypeScript(2)

[补] 仓库、分支、提交、合并、冲突、回滚、重构、调试、断点、日志、异常、堆栈、依赖、版本、编译、构建、部署、环境变量、端口、进程、权限、注册表、服务、开机自启、代理、证书、域名、超时、重试

## 5. 硬件系统

[原话] GPU(75)、CPU(48)、H100(19)、TPU(19)、NVLink(19)、TFLOPs(18)、MFU(18)、CUDA(7)、NVIDIA(5)

[补] 显卡、显存、驱动、功耗、散热、带宽、PCIe、主板、电源、核心数、超线程、温度、风扇、内存、固态硬盘、机械硬盘、算力、利用率、占空比、降频、显存溢出


## 6. 评测指标

[原话] GSM8K(27)、score(23)、recall(21)、F1(19)、MMLU(18)、NDCG(18)、MRR(18)、MSE(17)、AUC(12)、eval(8)

[补] 准确率、精确率、召回率、混淆矩阵、误报率、漏报率、困惑度、BLEU、CER、WER、MER、RTF、基准测试、验证集、测试集、过拟合评估、显著性检验、置信区间、标准误、样本量

## 7. RAG 检索

[原话] RAG(43)、BM25(14)、Chroma(5)、Milvus(4)、FAISS(4)、Qdrant(4)、retriever(4)、rerank(2)

[补] 向量、向量数据库、嵌入、召回、重排、分块、切分、索引、相似度、余弦距离、欧氏距离、倒排索引、混合检索、查询改写、上下文窗口

## 8. 数据工程

[原话] label(9)、TSV(61)、JSONL(12)

[补] 数据集、语料、样本、标注、清洗、去重、格式、编码、表头、字段、分片、切分、训练集、验证集、测试集、分布、采样、加权、平衡、合成数据、真实数据、声学条件

## 9. 产品平台

[原话] DeepSeek(45)、Google(32)、OpenAI(31)、Hugging Face(28)、DeepSeekMath(23)、LangChain(9)、LangGraph(9)

[补] Anthropic、Claude、GPT、Gemini、Llama、Mistral、Qwen、通义、文心、豆包、Kimi、智谱、Moonshot

## 10. 开源项目（本地 144 个目录里挑出来的）

[本地] llama.cpp、LangGraph、LibreChat、mem0、n8n、LMCache、vLLM、vLLM-omni、pipecat、supabase、markitdown、serena、home-assistant、OpenCode、Claude Code、Codex、GPT-SoVITS、index-tts、MoneyPrinterTurbo、deep-agents-from-scratch、a2a-samples、webmcp

[知名补] transformers、PyTorch、TensorFlow、JAX、PEFT、TRL、Accelerate、DeepSpeed、Megatron-LM、LLaMA-Factory、Unsloth、SGLang、LMDeploy、TensorRT-LLM、Ollama、LlamaIndex、CrewAI、AutoGen、Dify、AutoGPT、LiteLLM、Whisper、whisper.cpp、FunASR、Piper、CosyVoice、Stable Diffusion、ComfyUI、diffusers、Qdrant、Milvus、Chroma、Langfuse、Docker、Kubernetes、Redis、PostgreSQL、MongoDB、Nginx、Vercel

---

## 11. 不进清单的（简单或不会错）

study、txt、md、file、read、code、error、bug、app、log、hot、max、one、pass、zero、out、xx、ac、exe 这类，要么不会念出来，要么念了也不容易错。

## 12. 待定

1. 每块的具体词数分配还没定，按「每个高频词至少 200 条」算会很大，需要先删到真正必要的范围。
2. 开源项目名在真实语音里出现频率低，但错一次就很显眼，是否值得占用配额要你定。
