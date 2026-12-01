# -*- coding: utf-8 -*-
import json
MORE = {
 'int8': [
  'int8 的模型只有原来四分之一大。','int8 量化会把权重压成八位。','int8 在 cpu 上能跑到实时。',
  'int8 模型加载只要两秒。','int8 的精度损失可以接受。','int8 模型在低端设备上也能跑。',
  'int8 和 fp16 哪个更快？','int8 量化以后要重新评测。','int8 模型的显存占用只有几百兆。',
  'int8 的量化是一次性操作。','int8 模型适合放进手机应用。','int8 的评测口径要固定。',
  'int8 和 fp32 的差距不到零点三个点。','int8 模型要配固定版本运行时。','int8 的量化和训练无关。',
  'int8 模型跑出来的字数是验收关键。','int8 的量化器有几种实现。','int8 模型在插件里已经用了很久。',
  'int8 的模型文件要带词表。','int8 推理时线程数可以调大。','int8 模型在多核上更稳。',
  'int8 的量化会带来一点延迟吗？','int8 模型的部署最省事。','int8 的精度和速度要折中。',
  'int8 模型可以直接对比基线。','int8 的量化脚本在工具目录。','int8 模型的文件名要统一。',
  'int8 的模型跑全量要多久？','int8 的版本要写进交接单。','int8 模型是最接近线上的口径。',
  'int8 的量化只在部署前做一次。','int8 模型不需要显卡。','int8 的识别结果和 fp32 一致。',
  'int8 模型的配置在命令行传。','int8 的评测要关掉 itn。','int8 的模型有问题要回滚。',
  'int8 的量化误差集中在英文词。','int8 模型在笔记本上也能跑。','int8 的开销主要在解码。'],
 'paraformer': [
  'paraformer 的模型比 sensevoice 小。','paraformer 支持热词和上下文。','paraformer 的实时版延迟很低。',
  'paraformer 对英文的支持一般。','paraformer 在长句上更稳。','paraformer 的模型结构是并行解码。',
  'paraformer 的推理速度很快。','paraformer 的字错率略高一点。','paraformer 适合做实时字幕。',
  'paraformer 的版本有好几个。','paraformer 的热词要单独配。','paraformer 的模型不需要语言标签。',
  'paraformer 在中英混说上表现一般。','paraformer 的离线版更准。','paraformer 的显存占用小。',
  'paraformer 的模型能导出 onnx 吗？','paraformer 和 funasr 一起用。','paraformer 的 token 是拼音吗？',
  'paraformer 的模型训练数据不一样。','paraformer 的识别结果没有标点。','paraformer 的准确率和场景有关。',
  'paraformer 的流式版本更受欢迎。','paraformer 的模型体积小一半。','paraformer 的部署成本低。',
  'paraformer 的评测结果我存着。','paraformer 的速度优势在长音频。','paraformer 的错误集中在数字。',
  'paraformer 的热词功能很好用。','paraformer 的模型更新比较慢。','paraformer 的输入要做归一化。',
  'paraformer 的批处理更简单。','paraformer 的输出是逐字的。','paraformer 适合嵌入式设备。',
  'paraformer 的训练成本比 sensevoice 低。','paraformer 在方言上会掉点。','paraformer 的模型可以直接对比。',
  'paraformer 的延迟对实时场景很关键。','paraformer 的版本要钉死。','paraformer 的模型有中文专用版。'],
 'cuda': [
  'cuda 的版本要跟 pytorch 匹配。','cuda 显存不足时训练会直接崩。','cuda 的内核在 windows 上更挑驱动。',
  'cuda 出错以后进程会静默退出。','cuda 的显存占用要看峰值。','cuda 的利用率低说明数据加载慢。',
  'cuda 的多进程会抢显存。','cuda 的训练要固定设备号。','cuda 的混合精度能省显存。',
  'cuda 的显存碎片会越来越严重。','cuda 跑满时桌面会卡一下。','cuda 的温度要盯着看。',
  'cuda 的驱动版本不要随便升。','cuda 环境坏了要重装 torch。','cuda 的错误日志在训练日志里。',
  'cuda 的并行训练要设主端口。','cuda 的显存不够可以减 batch。','cuda 在训练时要看实时占用。',
  'cuda 的显卡型号要记录下来。','cuda 的显存预算要做计划。','cuda 的设备号和可见列表要对上。',
  'cuda 报非法内存访问要先降批。','cuda 的利用率到七成算正常。','cuda 的显存超过九成会换页。',
  'cuda 的两个进程会把卡顶死。','cuda 的训练和推理不能同时跑。','cuda 的显存泄漏要查代码。',
  'cuda 在虚拟环境里可能会找不到。','cuda 的版本要写进计划文档。','cuda 的显卡驱动要更新到最新。',
  'cuda 的显存占用要按进程看。','cuda 的性能波动和温度有关。','cuda 的模型越小越省显存。',
  'cuda 的推理比训练占得少。','cuda 的批大小影响显存。','cuda 在多卡上要设环境变量。',
  'cuda 的错误率不受影响。','cuda 的环境要备份一份。','cuda 的装法和 linux 不一样。'],
}
out = r'D:\Study\asr-finetune\tmp\tech-bank-more3.json'
json.dump(MORE, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(json.dumps({k: len(v) for k, v in MORE.items()}, ensure_ascii=False))
