# -*- coding: utf-8 -*-
"""同句双引擎音频对比：技术词库里同时有 gpt 和 index 版本的句子，各评一遍。"""
import json, os, random
T = 'D:/Study/asr-finetune'
bank = [json.loads(l) for l in open(os.path.join(T, '01-sentences/tech-bank.jsonl'), encoding='utf-8') if l.strip()]
both = []
for b in bank:
    g = os.path.join(T, '02-tts/wav-tech/gpt-sovits', b['id'] + '.wav')
    i = os.path.join(T, '02-tts/wav-tech/index-tts', b['id'] + '.wav')
    if os.path.exists(g) and os.path.exists(i):
        both.append((b, g, i))
random.seed(5)
samp = random.sample(both, min(50, len(both)))
rows = []
for b, g, i in samp:
    rows.append({'id': 'gpt-' + b['id'], 'wav': g, 'text': b['text_label']})
    rows.append({'id': 'idx-' + b['id'], 'wav': i, 'text': b['text_label']})
out = os.path.join(T, 'tmp/tech-dual-pairs.jsonl')
with open(out, 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('pairs', len(rows), 'both exist', len(both))
