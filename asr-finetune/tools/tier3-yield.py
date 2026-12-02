# -*- coding: utf-8 -*-
import json, os, re
SRC = 'D:/Study/asr-test/user-texts-clean.txt'
T = 'D:/Study/asr-finetune'
used = set()
for p in (T+'/05-test/scene-1500/manifest.jsonl', T+'/01-sentences/train-manifest.jsonl', T+'/01-sentences/train2-manifest.jsonl'):
    for l in open(p, encoding='utf-8'):
        if l.strip(): used.add(json.loads(l).get('raw','').strip())
lo, hi = chr(0x4e00), chr(0x9fff)
def is_cjk(ch): return lo <= ch <= hi
num_prefix = re.compile(r'^\s*(?:[0-9]+[\s.、)）．]+|[-*+>]\s+)')
def relax(raw): return num_prefix.sub('', raw.strip()).strip()
def ok(s):
    if not s or len(s) < 6 or len(s) > 200: return False
    cjk = sum(1 for c in s if is_cjk(c))
    if cjk == 0: return False
    if cjk / len(s) < 0.3: return False
    if re.search(r'[A-Za-z]:[\\/]', s): return False
    if re.search(r'[{}<>`=>]', s): return False
    if re.search(r'https?://', s, re.I): return False
    if re.search(r'(Time sampled|Browser time zone|system-reminder|tool_call)', s, re.I): return False
    return True
new = {}
for line in open(SRC, encoding='utf-8'):
    raw = line.rstrip('\n')
    if raw.strip() in used: continue
    for cand in (raw.strip(), relax(raw)):
        if ok(cand) and cand not in used and cand not in new:
            new[cand] = 1
            break
print('new candidates', len(new))
print('english among new', sum(1 for c in new if re.search(r'[A-Za-z]{2,}', c)))