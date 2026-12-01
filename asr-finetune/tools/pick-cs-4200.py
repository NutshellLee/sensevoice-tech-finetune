# -*- coding: utf-8 -*-
"""从 CS-Dialogue 训练池再抽 4200 条（排除 train-1000 已用）。"""
import json, os, pathlib
ROOT = r'D:\Study\asr-finetune'
CSWAV = r'D:\Study\asr-test\cs-dialogue\short_wav'
IDX = r'D:\Study\asr-test\cs-dialogue-index'
map_ = {}
for p in pathlib.Path(CSWAV).rglob('*.wav'):
    map_[p.stem] = str(p)
used = set()
lst = os.path.join(ROOT, '03-cs-dialogue', 'train-1000', 'list.txt')
if os.path.exists(lst):
    used = {x.strip() for x in open(lst, encoding='utf-8') if x.strip()}
clean = lambda s: ''.join(ch for ch in s if ch not in '<>|') if False else s
def strip_tags(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '<':
            j = s.find('>', i)
            if j > i and (j - i) <= 8:
                i = j + 1; continue
        out.append(s[i]); i += 1
    return ''.join(out).replace(' ', '')
pool = []
for line in open(os.path.join(IDX, 'train_text.txt'), encoding='utf-8'):
    if not line.strip(): continue
    parts = line.strip().split(' ', 1)
    if len(parts) < 2: continue
    cid, txt = parts
    if cid in used or cid not in map_: continue
    t = strip_tags(txt)
    if not t: continue
    pool.append({'id': cid, 'txt': t, 'p': map_[cid]})
step = max(1, len(pool) // 4200)
sample = [pool[i] for i in range(0, len(pool), step)][:4200]
out = os.path.join(ROOT, '03-cs-dialogue', 'train-4200')
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'items.jsonl'), 'w', encoding='utf-8') as f:
    for s in sample: f.write(json.dumps(s, ensure_ascii=False) + '\n')
print(json.dumps({'pool': len(pool), 'step': step, 'sampled': len(sample)}, ensure_ascii=False))
