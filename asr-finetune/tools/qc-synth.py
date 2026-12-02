# -*- coding: utf-8 -*-
"""对合成音频跑计划第 6 节质检四项 + 识别回检样本，按引擎统计。输出 tmp/qc-synth.json"""
import json, os, collections
import numpy as np, soundfile as sf
T = r'D:/Study/asr-finetune'
rows = []
for f in ('train2.jsonl', 'val2.jsonl'):
    for l in open(os.path.join(T, '04-train-data', f), encoding='utf-8'):
        if not l.strip(): continue
        r = json.loads(l)
        if r['src'] == 'synth': rows.append(r)
seen = set(); uniq = []
for r in rows:
    if r['id'] in seen: continue
    seen.add(r['id']); uniq.append(r)
stats = collections.defaultdict(lambda: collections.Counter())
bad_samples = []
for r in uniq:
    eng = 'gpt' if 'gpt-sovits' in r['wav'] else 'index'
    try:
        info = sf.info(r['wav']); x, sr = sf.read(r['wav'])
    except Exception:
        stats[eng]['read_error'] += 1; continue
    if x.ndim > 1: x = x.mean(1)
    n = len([c for c in r['text'] if not c.isspace()])
    d = len(x) / sr
    c = stats[eng]; c['n'] += 1
    # 1 时长匹配
    if not (0.15 <= d / max(1, n) <= 0.35): c['dur_fail'] += 1
    # 3 空音频
    if d < 0.3 or np.max(np.abs(x)) < 1e-4: c['empty_fail'] += 1
    # 4 削波
    if np.mean(np.abs(x) >= 0.999) > 0.001: c['clip_fail'] += 1
    # 2 长静音（20ms 帧，能量 < 0.01 连续 >= 0.8 秒）
    fn = int(sr * 0.02)
    env = np.array([np.sqrt(np.mean(x[i:i+fn]**2)) for i in range(0, len(x) - fn + 1, fn)])
    run = best = 0
    for v in env:
        if v < 0.01: run += 1; best = max(best, run)
        else: run = 0
    if best * 0.02 >= 0.8: c['silence_fail'] += 1
    if c['n'] % 700 == 0 and len(bad_samples) < 6:
        bad_samples.append({'id': r['id'], 'eng': eng, 'dur': round(d,2), 'chars': n})
out = {}
for eng, c in stats.items():
    n = c['n']
    out[eng] = {'n': n,
                'dur_fail_pct': round(c['dur_fail']/n*100, 2),
                'silence_fail_pct': round(c['silence_fail']/n*100, 2),
                'empty_fail_pct': round(c['empty_fail']/n*100, 2),
                'clip_fail_pct': round(c['clip_fail']/n*100, 2),
                'read_error': c['read_error']}
json.dump(out, open(os.path.join(T, 'tmp', 'qc-synth.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
