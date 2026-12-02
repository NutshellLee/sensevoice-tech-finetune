# -*- coding: utf-8 -*-
"""对比两引擎音频的噪声底与高频能量占比（听感差异不明显时，识别端敏感的那些量）。"""
import json, numpy as np, soundfile as sf, statistics
T = 'D:/Study/asr-finetune'
ps = [json.loads(l) for l in open(T + '/tmp/scene-pairs.jsonl', encoding='utf-8') if l.strip()]
gpt = [x for x in ps if 'gpt-sovits' in x['wav']][:40]
idx = [x for x in ps if 'index-tts' in x['wav']][:40]
def stats(path):
    x, sr = sf.read(path)
    if x.ndim > 1: x = x.mean(1)
    n = int(sr*0.02)
    env = np.array([np.sqrt(np.mean(x[i:i+n]**2)) for i in range(0, len(x)-n+1, n)])
    sil = env < np.percentile(env, 10)
    noise = float(np.sqrt(np.mean(x.reshape(-1)[:len(x)//n*n].reshape(-1)[: (len(x)//n)*n ]
)) if False else 0)
    # 频段能量
    sp = np.abs(np.fft.rfft(x)) ** 2
    fr = np.fft.rfftfreq(len(x), 1/sr)
    hf = float(sp[fr > 6000].sum() / max(1e-9, sp.sum()))
    mid = float(sp[(fr > 1000) & (fr < 4000)].sum() / max(1e-9, sp.sum()))
    return hf, mid
for name, rows in (('gpt', gpt), ('index', idx)):
    hfs, mids = [], []
    for r in rows:
        try:
            hf, mid = stats(r['wav']); hfs.append(hf); mids.append(mid)
        except Exception: pass
    print(name, 'n', len(hfs), '高频占比均值', round(statistics.mean(hfs),4), '中频占比均值', round(statistics.mean(mids),4))
