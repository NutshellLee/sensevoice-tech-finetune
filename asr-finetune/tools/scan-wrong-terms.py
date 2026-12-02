# -*- coding: utf-8 -*-
import json, re, collections
T = 'D:/Study/asr-finetune/04-train-data'
texts = []
for f in ('train2.jsonl', 'val2.jsonl'):
    for l in open(T + '/' + f, encoding='utf-8'):
        if l.strip():
            r = json.loads(l); texts.append((r['src'], r['text']))
pats = ['sense voice', 'sensevoice', 'science', 'sbo', 'in8', 'int 8', 'peraform', 'funa sr', 'funasr',
        'sherpa', 'onnx', 'paraformer', 'cuda', 'aishell', 'gpt', 'sovits', 'indextts', 'index tts']
for p in pats:
    n = sum(1 for s, t in texts if p in t.lower())
    if n: print(p, n)
