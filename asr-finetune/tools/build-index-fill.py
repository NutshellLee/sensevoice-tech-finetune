# -*- coding: utf-8 -*-
"""把第 2 档里用 GPT-SoVITS 音频的合成句挑出来，写 indexTTS 补合成清单。"""
import json, os
T = 'D:/Study/asr-finetune'
man = {}
for f in ('train-manifest.jsonl', 'train2-manifest.jsonl'):
    for l in open(os.path.join(T, '01-sentences', f), encoding='utf-8'):
        if l.strip():
            o = json.loads(l)
            man[o['id']] = o.get('text_tts') or o.get('raw')
tech = {}
for l in open(os.path.join(T, '01-sentences', 'tech-bank.jsonl'), encoding='utf-8'):
    if l.strip():
        o = json.loads(l)
        tech[o['id']] = o.get('text_tts')
rows = []
seen = set()
for f in ('train2.jsonl', 'val2.jsonl'):
    for l in open(os.path.join(T, '04-train-data', f), encoding='utf-8'):
        if not l.strip(): continue
        r = json.loads(l)
        if r['src'] != 'synth': continue
        if 'gpt-sovits' not in r['wav']: continue
        base = os.path.splitext(os.path.basename(r['wav']))[0]
        if base in seen: continue
        seen.add(base)
        txt = tech.get(base) if base.startswith('tech-') else man.get(base)
        if not txt: continue
        rows.append({'id': base, 'text': txt})
with open(os.path.join(T, '02-tts', 'index-fill-in.jsonl'), 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump([r['id'] for r in rows], open(os.path.join(T, 'tmp', 'index-fill-ids.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('need', len(rows))
