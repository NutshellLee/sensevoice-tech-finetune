# -*- coding: utf-8 -*-
"""对补合成的 indexTTS 音频跑计划第 6 节四项质检，输出 tmp/qc-fill.json"""
import json, os, collections
import numpy as np, soundfile as sf
T = 'D:/Study/asr-finetune'
rows = [json.loads(l) for l in open(os.path.join(T, '02-tts/index-fill-in.jsonl'), encoding='utf-8') if l.strip()]
dir_ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(T, '02-tts/wav-index-fill')
import sys
c = collections.Counter(); n = 0
for r in rows:
    p = os.path.join(dir_, r['id'] + '.wav')
    if not os.path.exists(p): c['missing'] += 1; continue
    try:
        info = sf.info(p); x, sr = sf.read(p)
    except Exception:
        c['read_error'] += 1; continue
    if x.ndim > 1: x = x.mean(1)
    cnt = len([ch for ch in r['text'] if not ch.isspace()])
    d = len(x) / sr
    n += 1
    if not (0.15 <= d / max(1, cnt) <= 0.35): c['dur_fail'] += 1
    if d < 0.3 or np.max(np.abs(x)) < 1e-4: c['empty_fail'] += 1
    if np.mean(np.abs(x) >= 0.999) > 0.001: c['clip_fail'] += 1
    fn = int(sr * 0.02)
    env = np.array([np.sqrt(np.mean(x[i:i+fn]**2)) for i in range(0, len(x) - fn + 1, fn)])
    run = best = 0
    for v in env:
        if v < 0.01: run += 1; best = max(best, run)
        else: run = 0
    if best * 0.02 >= 0.8: c['silence_fail'] += 1
out = {'n': n, 'missing': c['missing'], 'read_error': c['read_error'],
       'dur_fail_pct': round(c['dur_fail']/max(1,n)*100, 2),
       'silence_fail_pct': round(c['silence_fail']/max(1,n)*100, 2),
       'empty_fail_pct': round(c['empty_fail']/max(1,n)*100, 2),
       'clip_fail_pct': round(c['clip_fail']/max(1,n)*100, 2)}
json.dump(out, open(os.path.join(T, 'tmp/qc-fill.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))