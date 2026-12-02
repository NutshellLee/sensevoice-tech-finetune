# -*- coding: utf-8 -*-
"""合成句文本审计：英文词表 + 中文低频字清单。输出 tmp 下两个文件。"""
import json, re, collections
T = 'D:/Study/asr-finetune'
rows = []
for f in ('train2.jsonl', 'val2.jsonl'):
    for l in open(T + '/04-train-data/' + f, encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            if r['src'] == 'synth': rows.append(r)
en = collections.Counter(); zh = collections.Counter(); ctx = {}
for r in rows:
    for w in re.findall(r'[a-zA-Z]{2,}', r['text']): en[w.lower()] += 1
    for c in r['text']:
        if '\u4e00' <= c <= '\u9fff':
            zh[c] += 1
            if c not in ctx: ctx[c] = r['text'][:40]
with open(T + '/tmp/text-audit-en.tsv', 'w', encoding='utf-8') as f:
    f.write('word\tcount\n')
    for w, c in en.most_common(): f.write(w + '\t' + str(c) + '\n')
rare = [(c, n) for c, n in zh.items() if n <= 2]
rare.sort(key=lambda x: x[1])
with open(T + '/tmp/text-audit-zh.tsv', 'w', encoding='utf-8') as f:
    f.write('char\tcount\texample\n')
    for c, n in rare: f.write(c + '\t' + str(n) + '\t' + ctx.get(c, '') + '\n')
print('synth', len(rows), 'en words', len(en), 'zh chars', len(zh), 'rare<=2', len(rare))
