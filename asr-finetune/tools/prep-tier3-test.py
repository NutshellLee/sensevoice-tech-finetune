# -*- coding: utf-8 -*-
"""第 3 档技术词测试集准备：停顿整理后的 wav 校验、四项质检、生成 CER pairs。
用法: python prep-tier3-test.py
输入 05-test/tech-terms/tier3-test-200.jsonl
wav: 02-tts/wav-tech3-test-trim/<id>.wav
输出 tmp/qc-tech3-test.json, tmp/tier3-test-cer-pairs.jsonl
"""
import json, os, collections
import numpy as np, soundfile as sf
T = r'D:/Study/asr-finetune'
TEST = os.path.join(T, '05-test', 'tech-terms', 'tier3-test-200.jsonl')
WAV = os.path.join(T, '02-tts', 'wav-tech3-test-trim')
rows = [json.loads(l) for l in open(TEST, encoding='utf-8') if l.strip()]
stats = collections.Counter()
bad = []
pairs = []
for r in rows:
    wid = r['id']
    p = os.path.join(WAV, wid + '.wav')
    if not os.path.exists(p):
        stats['missing'] += 1
        continue
    try:
        info = sf.info(p); x, sr = sf.read(p)
    except Exception:
        stats['read_error'] += 1
        continue
    if x.ndim > 1: x = x.mean(1)
    n = len([c for c in r['text_label'] if not c.isspace()])
    d = len(x) / sr
    stats['n'] += 1
    why = None
    if not (0.15 <= d / max(1, n) <= 0.35): stats['dur_fail'] += 1; why = why or 'dur'
    if d < 0.3 or np.max(np.abs(x)) < 1e-4: stats['empty_fail'] += 1; why = why or 'empty'
    if np.mean(np.abs(x) >= 0.999) > 0.001: stats['clip_fail'] += 1; why = why or 'clip'
    fn = int(sr * 0.02)
    env = np.array([np.sqrt(np.mean(x[i:i+fn]**2)) for i in range(0, len(x) - fn + 1, fn)])
    run = best = 0
    for v in env:
        if v < 0.01: run += 1; best = max(best, run)
        else: run = 0
    if best * 0.02 >= 0.8: stats['silence_fail'] += 1; why = why or 'silence'
    if why and len(bad) < 50: bad.append({'id': wid, 'why': why, 'dur': round(d, 2), 'chars': n})
    pairs.append({'id': wid, 'wav': p, 'text': r['text_label']})
out = {'n': stats['n'], 'missing': stats['missing'], 'read_error': stats['read_error'],
       'dur_fail': stats['dur_fail'], 'silence_fail': stats['silence_fail'],
       'empty_fail': stats['empty_fail'], 'clip_fail': stats['clip_fail'],
       'bad_total': len(bad), 'bad_sample': bad}
json.dump(out, open(os.path.join(T, 'tmp', 'qc-tech3-test.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(os.path.join(T, 'tmp', 'tier3-test-cer-pairs.jsonl'), 'w', encoding='utf-8') as f:
    for p in pairs: f.write(json.dumps(p, ensure_ascii=False) + '\n')
print(json.dumps({k: out[k] for k in ('n','missing','dur_fail','silence_fail','empty_fail','clip_fail','bad_total')}, ensure_ascii=False), 'pairs', len(pairs))
