# -*- coding: utf-8 -*-
"""生成固定技术词句库 01-sentences/tech-bank.jsonl，每核心词 20 条。"""
import json, os
BANK = {
 'sensevoice': [
  '我用 sensevoice 试了一下，英文还是认错。','sensevoice 的识别速度还行，准确率一般。',
  '这版 sensevoice 模型有没有开 itn ？','把 sensevoice 换成 int8 以后再测一遍。',
  'sensevoice 对数字的处理不太稳定。','微调以后 sensevoice 反而把普通话忘了。',
  'sensevoice 的 onnx 导出有点麻烦。','我想看看 sensevoice 在长句上的表现。',
  'sensevoice 的标点符号基本没有。','用 sensevoice 转写会议录音靠谱吗？',
  'sensevoice 和 paraformer 哪个更好用？','这个场景用 sensevoice 够不够？',
  'sensevoice 的模型文件有多大？','部署 sensevoice 需要多少显存？',
  'sensevoice 支持多少种语言？','我用 sensevoice 测了十段音频。',
  'sensevoice 对英文单词的识别很差。','sensevoice 的推理速度比之前快了。',
  '换显卡以后 sensevoice 是不是更快？','sensevoice 的输出要自己加标点。'],
 'aishell': [
  'aishell 是标准普通话朗读数据集。','这次用 aishell 的训练集补朗读数据。',
  'aishell 的测试集有七千多条。','aishell 和 cs 对话是两种不同的口音。',
  '我在 aishell 上跑了一遍全量评测。','aishell 的基线错误率是百分之二点九五。',
  'aishell 门槛定在百分之三点二五。','aishell 的录音质量比较干净。',
  'aishell 每个说话人有多少条？','混入 aishell 以后退化就止住了。',
  'aishell 的训练集要不要再抽两千条？','用 aishell 的朗读句压住遗忘效果不错。',
  'aishell 全是朗读腔，跟对话差别大。','aishell 的数据能不能直接拿来微调？',
  '这次 aishell 的结果比基线还低。','aishell 的标注文本没有标点。',
  'aishell 的采样率是多少？','我把 aishell 放进了训练集的朗读部分。',
  'aishell 上最好的轮次不是最后一轮。','aishell 和场景集要分开评估。'],
 'sherpa-onnx': [
  'sherpa-onnx 是推理框架，不是训练框架。','我用 sherpa-onnx 加载 int8 模型。',
  'sherpa-onnx 在 cpu 上跑就行了。','sherpa-onnx 的 tokens 文件要自己准备。',
  'sherpa-onnx 支持 sensevoice 这类模型吗？','把 onnx 转成 sherpa-onnx 的格式。',
  'sherpa-onnx 的元数据要抄官方模型。','sherpa-onnx 的输入名字要改成 x 和 x length。',
  '线上语音插件用的就是 sherpa-onnx。','sherpa-onnx 的 int8 模型小很多。',
  '用 sherpa-onnx 跑全量要半个小时。','sherpa-onnx 的结果要和线上保持一致。',
  'sherpa-onnx 报错说找不到模型文件。','sherpa-onnx 的线程数可以调大。',
  'sherpa-onnx 能不能多进程并行？','sherpa-onnx 加载模型只要几秒。',
  '这个 sherpa-onnx 模型是量化过的。','sherpa-onnx 对中文数据支持不错。',
  '我把 sherpa-onnx 的路径写错了。','sherpa-onnx 的版本要固定，不要乱升级。'],
 'funasr': [
  'funasr 是阿里的语音识别框架。','微调要用 funasr 的训练脚本。',
  'funasr 的数据集类要选对，不然报错。','funasr 默认按 loss 保留权重，不对。',
  'funasr 的导出脚本在示例目录里。','用 funasr 加载微调后的权重。',
  'funasr 的验证间隔要按步数算。','funasr 训练要开混合精度吗？',
  'funasr 的 checkpoint 有两百多兆。','funasr 支持 cuda 和 cpu 两种设备。',
  'funasr 的配置写在 config 文件里。','funasr 的数据准备要先生成 jsonl。',
  '这次 funasr 训练把学习率降到两乘以十的负五次方。','funasr 的 warmup 要按总步数算。',
  'funasr 的日志里能看到每步的 loss。','用 funasr 跑一轮训练要一个小时。',
  'funasr 的模型可以直接导出 onnx。','funasr 的版本升级以后接口会变。',
  '我把 funasr 装在独立的虚拟环境里。','funasr 的训练脚本要传一堆参数。'],
 'onnx': [
  '把模型导出成 onnx 以后体积小一半。','onnx 模型可以在 cpu 上推理。',
  'onnx 的输入名字要和推理框架对齐。','这个 onnx 模型有一千兆。',
  'onnx 导出的退出码是一，但其实成功了。','onnx 的文件要先量化成 int8。',
  'onnx 和 pytorch 的结果会有细微差别。','我用 onnx 在显卡上跑过一版。',
  'onnx 的显卡版本需要额外装依赖。','onnx 导出前要改配置文件里的路径。',
  'onnx 模型的元数据要带上语言标签。','onnx 转换脚本会去掉多余输出。',
  'onnx 模型加载要几秒钟。','onnx 和 sherpa-onnx 是两个东西。',
  'onnx 模型太大，手机上放不下。','onnx 的量化可以减小体积。',
  'onnx 模型跑出来的结果和训练时不一致。','onnx 的文件命名要规范。',
  '这个 onnx 模型是用微调后的权重导出的。','onnx 的推理速度比 pytorch 快。'],
 'int8': [
  '量化成 int8 以后速度提升明显。','int8 模型在 cpu 上跑得很稳。',
  'int8 的精度损失大不大？','我用 int8 模型跑全量评测。',
  'int8 和 float32 的结果不能直接比。','int8 模型只有两百多兆。',
  '把 int8 模型放到线上插件里。','int8 量化要去掉多余的输出。',
  'int8 模型加载快，占用内存少。','这次 int8 全量跑了三十分钟。',
  'int8 模型的输出要跟 fp32 对齐检查。','int8 量化以后准确率掉零点二。',
  'int8 适合部署，不适合训练。','我把 int8 模型和 fp32 都测了一遍。',
  'int8 模型的体积小很多。','用 int8 跑评测要开多线程。',
  'int8 模型的错误率和基线差不多。','int8 量化需要一次校准数据。',
  'int8 模型在手机上也能跑。','int8 这个方案线上已经在用了。'],
 'paraformer': [
  'paraformer 是非自回归的语音模型。','paraformer 的速度比 sensevoice 快。',
  'paraformer 对长音频处理更稳。','我用 paraformer 对比过准确率。',
  'paraformer 的显存占用低一些。','paraformer 和 sensevoice 互有胜负。',
  'paraformer 支持热词吗？','paraformer 的上下文版本效果更好。',
  '这次没用 paraformer，用的是 sensevoice。','paraformer 的输出没有标点。',
  'paraformer 的模型体积不大。','paraformer 适合实时转写。',
  'paraformer 在方言上的表现一般。','paraformer 的推理延迟很低。',
  'paraformer 需要单独准备词表。','paraformer 的准确率略低于 sensevoice。',
  '我把 paraformer 也拉进来对比了。','paraformer 的训练脚本不一样。',
  'paraformer 和 funasr 是一套的。','paraformer 在噪声环境里更稳。'],
 'cuda': [
  'cuda 驱动装好以后才能用显卡。','这版 pytorch 对应的 cuda 版本是十二点六。',
  'cuda 显存不够会报非法内存访问。','训练时要看 cuda 的显存占用。',
  'cuda 版本和驱动不匹配会报错。','两个进程同时跑会把 cuda 显存顶满。',
  'cuda 出错的时候进程退出码还是零。','用 cuda 跑训练比 cpu 快很多。',
  'cuda 的内存碎片会导致换页。','显卡上的 cuda 利用率应该跑到七八成。',
  'cuda 环境要单独建虚拟环境。','这个错误是 cuda 内存不足引起的。',
  'cuda 版本升级以后要重装 pytorch。','训练日志里会打印 cuda 设备号。',
  'cuda 支持混合精度训练。','我把 cuda 可见设备设成零号卡。',
  'cuda 跑满的时候桌面会黑一下。','cuda 的显存峰值要记录下来。',
  '这张卡的 cuda 核心数是多少？','cuda 环境坏了只能重装。'],
}
rows = []
i = 0
for term, sentences in BANK.items():
    for s in sentences:
        i += 1
        rows.append({'id': f'tech-{i:04d}', 'term': term, 'text_tts': s, 'text_label': s})
out_dir = r'D:\Study\asr-finetune\01-sentences'
os.makedirs(out_dir, exist_ok=True)
p = os.path.join(out_dir, 'tech-bank.jsonl')
with open(p, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(json.dumps({'total': len(rows), 'perTerm': {k: len(v) for k, v in BANK.items()}}, ensure_ascii=False))
