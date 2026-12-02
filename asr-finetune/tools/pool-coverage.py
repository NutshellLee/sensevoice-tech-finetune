# -*- coding: utf-8 -*-
import json, os, collections
T = 'D:/Study/asr-finetune/02-tts'
def ex(p): return os.path.exists(p)
c = collections.Counter(); items = []
for l in open('D:/Study/asr-finetune/01-sentences/tech-bank.jsonl', encoding='utf-8'):
    if not l.strip(): continue
    o = json.loads(l); i = o['id']
    g = ex(f'{T}/wav-tech/gpt-sovits/{i}.wav'); x = ex(f'{T}/wav-tech/index-tts/{i}.wav')
    items.append((i, g, x))
for man, base in (('train-manifest.jsonl', 'wav'), ('train2-manifest.jsonl', 'wav-train2')):
    for l in open('D:/Study/asr-finetune/01-sentences/' + man, encoding='utf-8'):
        if not l.strip(): continue
        o = json.loads(l); i = o['id']
        g = ex(f'{T}/{base}/gpt-sovits/{i}.wav')
        x = ex(f'{T}/{base}/index-tts/{i}.wav') or ex(f'{T}/wav-index-fill/{i}.wav')
        items.append((i, g, x))
seen = set(); uniq = []
for it in items:
    if it[0] in seen: continue
    seen.add(it[0]); uniq.append(it)
for i, g, x in uniq:
    c[('gpt' if g else '') + ('index' if x else '')] += 1
print('唯一句', len(uniq), dict(c))
