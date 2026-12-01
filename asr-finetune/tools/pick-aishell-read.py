# -*- coding: utf-8 -*-
import os, json, random
import soundfile as sf
DIR = r'D:\Study\datasets\aishell'
trans = {}
for line in open(os.path.join(DIR, 'aishell_transcript_v0.8.txt'), encoding='utf-8'):
    p = line.strip().split(' ', 1)
    if len(p) == 2:
        trans[p[0]] = p[1].replace(' ', '')
wavs = []
for root, _, files in os.walk(os.path.join(DIR, 'wav')):
    for f in files:
        if f.endswith('.wav'):
            wavs.append(os.path.join(root, f))
random.seed(11)
random.shuffle(wavs)
picked = []
for w in wavs:
    key = os.path.splitext(os.path.basename(w))[0]
    if key not in trans:
        continue
    try:
        info = sf.info(w)
    except Exception:
        continue
    if 2.0 <= info.duration <= 8.0:
        picked.append({'id': key, 'wav': w, 'text': trans[key], 'second': round(info.duration, 2)})
    if len(picked) >= 2200:
        break
out = r'D:\Study\asr-finetune\03-aishell-read'
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'items.jsonl'), 'w', encoding='utf-8') as f:
    for r in picked:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(json.dumps({'wavs': len(wavs), 'picked': len(picked), 'out': out}, ensure_ascii=False))