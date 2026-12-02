# -*- coding: utf-8 -*-
"""只审计合成句的文本：已知错形 + 英文词清单。"""
import json, re, collections
T = 'D:/Study/asr-finetune/04-train-data'
rows = []
for f in ('train2.jsonl', 'val2.jsonl'):
    for l in open(T + '/' + f, encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            if r['src'] == 'synth': rows.append(r)
known = ['sbo', 'science', 'peraform', 'in8', '进钟条', '多余种', '复荷', '剪的认', '真句', '手断']
hits = []
for r in rows:
    t = r['text'].lower()
    for k in known:
        if k in t:
            hits.append((r['id'], k, r['text'][:50])); break
print('合成句', len(rows), '已知错形命中', len(hits))
for h in hits[:12]: print(h[1], '|', h[2])
cnt = collections.Counter()
for r in rows:
    for w in set(re.findall(r'[a-zA-Z]{2,}', r['text'])): cnt[w.lower()] += 1
print('合成句英文词种类', len(cnt), '前 20:', cnt.most_common(20))
