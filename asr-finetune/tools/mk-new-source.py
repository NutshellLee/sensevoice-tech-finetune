# -*- coding: utf-8 -*-
import json, os, re
SRC = 'D:/Study/asr-test/user-texts-clean.txt'
T = 'D:/Study/asr-finetune'
used = set()
for p in (T+'/05-test/scene-1500/manifest.jsonl', T+'/01-sentences/train-manifest.jsonl', T+'/01-sentences/train2-manifest.jsonl'):
    for l in open(p, encoding='utf-8'):
        if l.strip(): used.add(json.loads(l).get('raw','').strip())
prefix = re.compile(r'^\s*(?:[0-9]+[\s.、)）．]+|[-*+>]\s+)')
out = []
for line in open(SRC, encoding='utf-8'):
    raw = line.rstrip('\n').strip()
    if not raw or raw in used: continue
    if prefix.match(raw):
        s = prefix.sub('', raw).strip()
        if s and s not in used:
            out.append(s); continue
    out.append(raw)
with open(T+'/tmp/user-texts-new.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out) + '\n')
print('new source lines', len(out))