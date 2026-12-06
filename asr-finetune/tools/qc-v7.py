# -*- coding: utf-8 -*-
"""v7 新合成音频四项质检：按 items.jsonl 逐条检查时长匹配、长静音、空音频、削波。
用法: python qc-v7.py <items.jsonl> <wav_dir> [out.json]
"""
import json, os, sys, collections
import numpy as np, soundfile as sf

ITEMS, DIR = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else r'D:/Study/asr-finetune/tmp/qc-v7.json'
SHOW = int(sys.argv[4]) if len(sys.argv) > 4 else 20
rows = [json.loads(l) for l in open(ITEMS, encoding='utf-8') if l.strip()]
c = collections.Counter(); bad = []
for r in rows:
    p = os.path.join(DIR, r['id'] + '.wav')
    if not os.path.exists(p):
        c['missing'] += 1; bad.append({'id': r['id'], 'why': 'missing'}); continue
    try:
        info = sf.info(p); x, sr = sf.read(p)
    except Exception:
        c['read_error'] += 1; bad.append({'id': r['id'], 'why': 'read_error'}); continue
    if x.ndim > 1: x = x.mean(1)
    cnt = len([ch for ch in r['text'] if not ch.isspace()])
    d = len(x) / sr
    c['n'] += 1
    why = []
    if not (0.15 <= d / max(1, cnt) <= 0.35): c['dur_fail'] += 1; why.append('dur')
    if d < 0.3 or np.max(np.abs(x)) < 1e-4: c['empty_fail'] += 1; why.append('empty')
    if np.mean(np.abs(x) >= 0.999) > 0.001: c['clip_fail'] += 1; why.append('clip')
    fn = int(sr * 0.02)
    env = np.array([np.sqrt(np.mean(x[i:i+fn]**2)) for i in range(0, len(x) - fn + 1, fn)]) if len(x) >= fn else np.array([1.0])
    run = best = 0
    for v in env:
        if v < 0.01: run += 1; best = max(best, run)
        else: run = 0
    if best * 0.02 >= 0.8: c['silence_fail'] += 1; why.append('silence')
    if why: bad.append({'id': r['id'], 'why': '+'.join(why), 'dur': round(d, 2), 'chars': cnt})
n = c['n'] or 1
res = {'n': c['n'], 'missing': c['missing'], 'read_error': c['read_error'],
       'dur_fail': c['dur_fail'], 'dur_fail_pct': round(c['dur_fail']/n*100, 2),
       'silence_fail': c['silence_fail'], 'silence_fail_pct': round(c['silence_fail']/n*100, 2),
       'empty_fail': c['empty_fail'], 'clip_fail': c['clip_fail'],
       'bad_total': len(bad), 'bad_sample': bad[:SHOW]}
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: res[k] for k in ('n','missing','read_error','dur_fail_pct','silence_fail_pct','empty_fail','clip_fail','bad_total')}, ensure_ascii=False))
