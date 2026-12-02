# -*- coding: utf-8 -*-
import json, os
T = 'D:/Study/asr-finetune'
tech = [json.loads(l) for l in open(T + '/01-sentences/tech-bank.jsonl', encoding='utf-8') if l.strip()]
plain = []
for man, base in (('train-manifest.jsonl', 'wav'), ('train2-manifest.jsonl', 'wav-train2')):
    for l in open(T + '/01-sentences/' + man, encoding='utf-8'):
        if l.strip():
            o = json.loads(l); plain.append(o['id'])
plain = list(dict.fromkeys(plain))
print('tech', len(tech), 'plain 去重', len(plain), '合计', len(tech) + len(plain))
g = i = n = 0
for o in tech:
    has_g = os.path.exists(T + '/02-tts/wav-tech/gpt-sovits/' + o['id'] + '.wav')
    has_i = os.path.exists(T + '/02-tts/wav-tech/index-tts/' + o['id'] + '.wav')
    if has_g or has_i: n += 1
    g += has_g; i += has_i
print('tech 有 gpt', g, '有 index', i, '有任一', n)
