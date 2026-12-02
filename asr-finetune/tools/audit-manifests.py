# -*- coding: utf-8 -*-
import json, os, collections
T = 'D:/Study/asr-finetune'
m1 = [json.loads(l) for l in open(os.path.join(T, '01-sentences/train-manifest.jsonl'), encoding='utf-8') if l.strip()]
m2 = [json.loads(l) for l in open(os.path.join(T, '01-sentences/train2-manifest.jsonl'), encoding='utf-8') if l.strip()]
i1 = {o['id'] for o in m1}; i2 = {o['id'] for o in m2}
print('m1', len(m1), 'm2', len(m2), 'id 交集', len(i1 & i2))
print('m1 sample', [o['id'] for o in m1[:3]], 'm2 sample', [o['id'] for o in m2[:3]])
dup1 = [k for k, v in collections.Counter(o['id'] for o in m1).items() if v > 1]
print('m1 内部重复', len(dup1))
