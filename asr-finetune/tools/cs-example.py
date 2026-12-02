# -*- coding: utf-8 -*-
import json, random
T = 'D:/Study/asr-finetune/04-train-data'
random.seed(2)
for name, f in (('v3', 'train2-v3.jsonl'), ('v5', 'train2.jsonl')):
    rows = [json.loads(l) for l in open(T + '/' + f, encoding='utf-8') if l.strip()]
    cs = [r for r in rows if r['src'] == 'cs']
    samp = random.sample(cs, 3)
    print('== ' + name + ' CS 示例')
    for r in samp:
        print(' ', r['text'][:60])
