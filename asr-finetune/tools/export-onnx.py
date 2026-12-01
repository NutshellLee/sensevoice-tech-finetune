# -*- coding: utf-8 -*-
import sys
from funasr import AutoModel
m = AutoModel(model=sys.argv[1], device='cpu')
print('EXPORTED', m.export(type='onnx', quantize=False))
