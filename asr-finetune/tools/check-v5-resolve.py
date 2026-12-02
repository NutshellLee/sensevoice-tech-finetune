# -*- coding: utf-8 -*-
"""预检 build-tier2-v5 的音频解析：tech 与 plain 各能解析多少条 index 音频。"""
import json, os
T = 'D:/Study/asr-finetune'
def exists(*p): return os.path.exists(os.path.join(T, '02-tts', *p))
tech = [json.loads(l) for l in open(os.path.join(T, '01-sentences/tech-bank.jsonl'), encoding='utf-8') if l.strip()]
t_ok = 0; t_fill = 0
for o in tech:
    if exists('wav-tech', 'index-tts', o['id'] + '.wav'): t_ok += 1
    elif exists('wav-index-fill', o['id'] + '.wav'): t_fill += 1
plain = []
for man, base in (('train-manifest.jsonl', 'wav'), ('train2-manifest.jsonl', 'wav-train2')):
    for l in open(os.path.join(T, '01-sentences', man), encoding='utf-8'):
        if not l.strip(): continue
        o = json.loads(l)
        if exists(base, 'index-tts', o['id'] + '.wav'): plain.append('idx')
        elif exists('wav-index-fill', o['id'] + '.wav'): plain.append('fill')
        else: plain.append('none')
from collections import Counter
print('tech 有 index', t_ok, '待补', t_fill, '总', len(tech))
print('plain', dict(Counter(plain)), '总', len(plain))
