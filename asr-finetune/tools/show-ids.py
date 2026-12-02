# -*- coding: utf-8 -*-
import json
want = {'syn-train-1829','syn-train-2938','syn-train-3861','syn-train-3369','syn-train-2619'}
out = []
for man in ('train-manifest.jsonl','train2-manifest.jsonl'):
    for l in open('D:/Study/asr-finetune/01-sentences/' + man, encoding='utf-8'):
        if not l.strip(): continue
        o = json.loads(l)
        if 'syn-' + o['id'] in want or o['id'] in want:
            out.append((o['id'], o.get('raw') or o.get('text_tts')))
for i, t in out:
    print(i, '|', t[:140])
