# -*- coding: utf-8 -*-
import json, os, collections
T = 'D:/Study/asr-finetune'
rows = [json.loads(l) for l in open(os.path.join(T, '04-train-data/train2.jsonl'), encoding='utf-8') if l.strip()]
val = [json.loads(l) for l in open(os.path.join(T, '04-train-data/val2.jsonl'), encoding='utf-8') if l.strip()]
print('train rows', len(rows), 'val rows', len(val), 'sum', len(rows)+len(val))
print('train src', dict(collections.Counter(r['src'] for r in rows)))
ids = collections.Counter(r['id'] for r in rows)
dup = [k for k, v in ids.items() if v > 1]
print('train 重复 id 数', len(dup))
vid = {r['id'] for r in val}
overlap = vid & set(ids)
print('train/val id 交集', len(overlap))
