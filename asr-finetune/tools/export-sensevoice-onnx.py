# -*- coding: utf-8 -*-
from funasr import AutoModel
m = AutoModel(model=r'D:\Study\asr-finetune\06-runs\sensevoice-1', device='cpu')
print('loaded')
out = m.export(type='onnx', quantize=False)
print('EXPORTED', out)
