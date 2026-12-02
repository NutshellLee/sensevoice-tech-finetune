# -*- coding: utf-8 -*-
import json, re, collections
T = 'D:/Study/asr-finetune/04-train-data'
rows = []
for f in ('train2.jsonl', 'val2.jsonl'):
    for l in open(T + '/' + f, encoding='utf-8'):
        if l.strip(): rows.append(json.loads(l))
cnt = collections.Counter()
by_src = collections.Counter()
for r in rows:
    words = re.findall(r'[a-zA-Z]{2,}', r['text'])
    for w in set(words): cnt[w.lower()] += 1
    if words: by_src[r['src']] += 1
print('含英文句数', dict(by_src), '总行', len(rows))
print('英文词不同数', len(cnt))
for w, c in cnt.most_common(25): print(w, c)
