# -*- coding: utf-8 -*-
import json, os
T = 'D:/Study/asr-finetune'
used = set()
for p in (os.path.join(T,'05-test/scene-1500/manifest.jsonl'),
          os.path.join(T,'01-sentences/train-manifest.jsonl'),
          os.path.join(T,'01-sentences/train2-manifest.jsonl')):
    for l in open(p, encoding='utf-8'):
        if l.strip():
            o = json.loads(l)
            used.add(o.get('raw','').strip())
pool = [json.loads(l) for l in open(os.path.join(T,'tmp/tier3-pool.jsonl'), encoding='utf-8') if l.strip()]
dup = [x for x in pool if x['raw'].strip() in used]
print('pool', len(pool), 'used', len(used), 'overlap', len(dup))
