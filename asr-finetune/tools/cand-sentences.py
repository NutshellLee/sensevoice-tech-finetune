# -*- coding: utf-8 -*-
"""把含低频字的合成句抽出来，供逐条人工判错。输出 tmp/cand-sentences.tsv"""
import json, collections
T = 'D:/Study/asr-finetune'
rows = []
for f in ('train2.jsonl', 'val2.jsonl'):
    for l in open(T + '/04-train-data/' + f, encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            if r['src'] == 'synth': rows.append(r)
zh = collections.Counter()
for r in rows:
    for c in r['text']:
        if '\u4e00' <= c <= '\u9fff': zh[c] += 1
rare = {c for c, n in zh.items() if n <= 2}
out = []
for r in rows:
    if any(c in rare for c in r['text']):
        out.append((r['id'], r['text']))
with open(T + '/tmp/cand-sentences.tsv', 'w', encoding='utf-8') as f:
    for i, t in out: f.write(i + '\t' + t + '\n')
print('含低频字的句子', len(out))
