# -*- coding: utf-8 -*-
import json
MORE = {
 'sherpa-onnx': [
  'sherpa-onnx 的模型目录要带 tokens 文件。','sherpa-onnx 的识别器初始化很慢吗？','用 sherpa-onnx 跑实时音频要开流式。',
  'sherpa-onnx 在 arm 上也能跑。','sherpa-onnx 的输入长度是采样点数。','sherpa-onnx 需要十六 k 采样率。',
  'sherpa-onnx 的模型转换脚本在社区里。','sherpa-onnx 的量化模型更小。','sherpa-onnx 报错说元数据缺失。',
  'sherpa-onnx 的识别结果要自己拼。','sherpa-onnx 支持多线程解码。','sherpa-onnx 的日志默认是英文。',
  '我把 sherpa-onnx 装到独立环境里。','sherpa-onnx 的版本和模型要对上。','sherpa-onnx 的模型路径不能有中文。',
  'sherpa-onnx 跑全量比 pytorch 快。','sherpa-onnx 的 int8 模型很省内存。','sherpa-onnx 的识别器要复用一个。',
  'sherpa-onnx 的输出有语言标签。','sherpa-onnx 的模型可以直接放进插件。','sherpa-onnx 的多进程会争抢线程。',
  'sherpa-onnx 的精度和 fp32 有差别。','sherpa-onnx 的测试集要固定。','sherpa-onnx 的评测脚本要能断点续跑。',
  'sherpa-onnx 的模型结构改过了。','sherpa-onnx 的输入名字必须对。','sherpa-onnx 的输出去掉多余张量。',
  'sherpa-onnx 的元数据里有语言配置。','sherpa-onnx 的模型是两阶段的吗？','sherpa-onnx 的安装需要编译吗？',
  '用 sherpa-onnx 跑长音频会截断。','sherpa-onnx 的识别速度受线程数影响。','sherpa-onnx 的模型加载要拷到本地。',
  'sherpa-onnx 的日志里能看到错误率吗？','sherpa-onnx 的 t o k e n s 文件是两列。','sherpa-onnx 的模型要配词表。',
  'sherpa-onnx 的结果要和线上一致。','sherpa-onnx 的评测要在 cpu 上跑。','sherpa-onnx 的模型量化过一次。',
  'sherpa-onnx 的离线识别够用了。'],
 'funasr': [
  'funasr 的数据加载要开多进程。','funasr 的训练日志会刷很多行。','funasr 的验证集要混三个域。',
  'funasr 的模型配置在 config 里。','funasr 的训练脚本要传一堆加加参数。','funasr 的 checkpoint 有几个 g。',
  'funasr 的导出要用模型的 export 接口。','funasr 的 auto model 会检查更新。','funasr 的版本更新要小心。',
  'funasr 的日志里有每步的耗时。','funasr 支持 b f 十六混合精度。','funasr 的 w a r m u p 要按步数算。',
  'funasr 的数据集类选错会报 key 错误。','funasr 的 token 化要提前做。','funasr 的推理和训练是两套接口。',
  'funasr 的模型加载会找缓存。','funasr 的默认设备是 c p u。','funasr 的配置文件会被覆盖。',
  'funasr 的训练要设 rank 和 world size。','funasr 的分布式启动在 windows 上会挂。',
  'funasr 的样本过滤会丢掉长音频。','funasr 的 batch 按 token 数算。','funasr 的 scheduler 有 warmup。',
  'funasr 的模型可以导出成 onnx。','funasr 的徽标是阿里的。','funasr 的识别结果带标点吗？',
  'funasr 的版本是四点二九。','funasr 的模型下载走魔搭。','funasr 的训练要设输出目录。',
  'funasr 的 checkpoint 按 loss 排序。','funasr 的保留策略要改。','funasr 的验证间隔按步数。',
  'funasr 的训练脚本在 bin 目录。','funasr 的依赖会和别的包冲突。','funasr 的模型支持中英混说。',
  'funasr 的微调教程在示例里。','funasr 的日志格式不好解析。','funasr 的模型可以直接用。',
  'funasr 的版本要和模型对上。','funasr 的训练要固定随机种子。'],
 'onnx': [
  'onnx 模型需要配一个 tokens 文件。','onnx 的导出会包含多余的输出。','onnx 的检查工具会报形状不匹配。',
  'onnx 模型的输入名可以改。','onnx 的动态轴要设对。','onnx 量化要用校准数据。',
  'onnx 的量化脚本会警告预处理。','onnx 模型在 cpu 上延迟稳定。','onnx 的显卡推理要装 cuda 版。',
  'onnx 模型的体积和层数有关。','onnx 的 metadata 里有语言标记。','onnx 的模型可以直接给 sherpa 用吗？',
  'onnx 的转换要在 fp32 阶段做。','onnx 模型跑出来的字数是关键验收指标。','onnx 的文件要从训练目录拷出来。',
  'onnx 的导出脚本要指定输出目录。','onnx 模型可能带外部数据文件。','onnx 的图要先检查再量化。',
  'onnx 的模型版本要记录下来。','onnx 的推理结果和 pytorch 有细微差异。','onnx 的量化误差要评估。',
  'onnx 模型适合边缘设备部署。','onnx 的节点名要和框架对齐。','onnx 的导出失败要看退出码。',
  'onnx 的模型文件有九百多兆。','onnx 的 int8 版本只有两百多兆。','onnx 的转换脚本我改过好几次。',
  'onnx 模型的准确率会掉一点点。','onnx 的推理要关掉 itn。','onnx 的模型要固定一个版本。',
  'onnx 的导出要用训练时的配置。','onnx 的模型不能直接用原始权重。','onnx 的量化器在 windows 上能跑。',
  'onnx 的输入是十六 k 采样。','onnx 的模型支持批量推理吗？','onnx 的推理框架有好几个。',
  'onnx 的模型要测加载时间。','onnx 的导出完要检查文件大小。','onnx 的模型是部署的关键产物。'],
}
out = r'D:\Study\asr-finetune\tmp\tech-bank-more2.json'
json.dump(MORE, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(json.dumps({k: len(v) for k, v in MORE.items()}, ensure_ascii=False))
