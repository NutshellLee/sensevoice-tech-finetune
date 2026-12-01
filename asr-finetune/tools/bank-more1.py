# -*- coding: utf-8 -*-
import json
MORE = {
 'sensevoice': [
  'sensevoice 对口语的容错比较差。','这个 sensevoice 版本是量化过的。','sensevoice 的模型参数有多少？',
  '我把 sensevoice 放在显卡上跑。','sensevoice 的长音频会截断。','sensevoice 的输出没有大小写。',
  '用 sensevoice 做实时转写会有延迟。','sensevoice 对专有名词几乎全靠猜。','sensevoice 的普通话识别不错。',
  '微调 sensevoice 之前要先准备数据。','sensevoice 的英文识别是短板。','sensevoice 的模型可以直接换。',
  '我在 sensevoice 上加了热词。','sensevoice 和 whisper 哪个准？','sensevoice 对数字的读法有讲究。',
  'sensevoice 的日志里有每句耗时。','sensevoice 的调用接口很简单。','用 sensevoice 跑一千条要几分钟。',
  'sensevoice 在低配电脑上也能跑。','sensevoice 的模型需要固定版本。','sensevoice 的识别结果要做后处理。',
  '我把 sensevoice 的输出和人工标注比了一遍。','sensevoice 对情绪变化不敏感。','sensevoice 的输入要做重采样。',
  'sensevoice 的标点得靠 itn 开关。','sensevoice 在多说话人场景会串音。','sensevoice 的模型导出过好几次。',
  'sensevoice 的错误集中在英文词。','sensevoice 的训练集要不要加朗读数据？','sensevoice 的推理代码是开源的。',
  '这个 sensevoice 模型是微调过的。','sensevoice 的准确率还可以再提。','sensevoice 的模型结构不复杂。',
  '用 sensevoice 做对比实验很方便。','sensevoice 对背景噪声比较敏感。','sensevoice 的显存占用不高。',
  '我把 sensevoice 的路径改对了。','sensevoice 的版本和 funasr 要对上。','sensevoice 的模型文件放在缓存里。',
  'sensevoice 的评测要跑全量才有意义。'],
 'aishell': [
  'aishell 的说话人有四百个。','aishell 每条音频五秒左右。','aishell 的训练集有一百多小时。',
  'aishell 的标注格式很简单。','aishell 里的句子都是新闻风格。','aishell 和日常说话差别很大。',
  'aishell 的全量评测要三十分钟。','aishell 的子集噪声比较大。','aishell 的门槛按基线加零点三算。',
  'aishell 的朗读数据最对症。','aishell 的测试集不能进训练。','aishell 的说话人和测试不重叠。',
  '我把 aishell 的朗读句抽了两千条。','aishell 的音频是十六 k 采样。','aishell 的标注里有数字和英文。',
  'aishell 的错误率在百分之三左右。','aishell 的训练集要不要多抽一点？','aishell 的朗读腔会影响对话场景。',
  'aishell 的模型泛化到别的语料一般。','aishell 的评测脚本要固定版本。','aishell 的数据下载要十几 g。',
  'aishell 的句子里有专门的测试句。','aishell 的说话人分布比较均衡。','aishell 的录音设备质量不错。',
  '我把 aishell 的朗读句按长度筛了一遍。','aishell 的基线是所有比较的锚点。','aishell 的评测要关掉 itn。',
  'aishell 的数字读法对模型是个考验。','aishell 的标点全部去掉再评测。','aishell 的子集和全量结论要分开说。',
  'aishell 的训练数据占比不能太低。','aishell 的朗读句要占三成以上。','aishell 的模型在噪声下会掉点。',
  'aishell 的结果和线上部署要一致。','aishell 的评测口径写在计划里。','aishell 的基线是三套里最硬的。',
  'aishell 的句子长度分布偏短。','aishell 的测试集有七千多条。','aishell 的微调效果最直接。',
  'aishell 的全量数字才作数。'],
}
out = r'D:\Study\asr-finetune\tmp\tech-bank-more1.json'
json.dump(MORE, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(json.dumps({k: len(v) for k, v in MORE.items()}, ensure_ascii=False))
