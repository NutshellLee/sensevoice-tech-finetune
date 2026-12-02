# -*- coding: utf-8 -*-
"""验证停顿整理对合成音频识别的影响：抽 10 条 GPT 训练音频，原样 vs 整理后，各跑识别回检。"""
import json, os, random
import numpy as np, soundfile as sf
T = r'D:/Study/asr-finetune'
OUT = os.path.join(T, 'tmp', 'trim-test')
os.makedirs(OUT, exist_ok=True)
rows = []
for f in ('train2.jsonl', 'val2.jsonl'):
    for l in open(os.path.join(T, '04-train-data', f), encoding='utf-8'):
        if not l.strip(): continue
        r = json.loads(l)
        if r['src'] == 'synth' and 'gpt-sovits' in r['wav']:
            rows.append(r)
random.seed(3)
samp = random.sample(rows, 10)
def trim(x, sr, thr=0.01):
    fn = int(sr * 0.02)
    env = np.array([np.sqrt(np.mean(x[i:i+fn]**2)) for i in range(0, len(x)-fn+1, fn)])
    out = []; i = 0
    while i < len(env):
        if env[i] < thr:
            j = i
            while j < len(env) and env[j] < thr: j += 1
            seg = j - i
            keep = seg
            if seg * 0.02 > 0.7: keep = max(1, int(0.35 / 0.02))
            out.append(i); out.append(min(i + keep, len(env)))
            i = j
        else:
            i += 1
    # 简化：按帧重建
    keep_frames = np.ones(len(env), dtype=bool)
    i = 0
    while i < len(env):
        if env[i] < thr:
            j = i
            while j < len(env) and env[j] < thr: j += 1
            seg = j - i
            if seg * 0.02 > 0.7:
                keep = max(1, int(0.35 / 0.02))
                keep_frames[i+keep:j] = False
            i = j
        else:
            i += 1
    x2 = np.concatenate([x[k*fn:min((k+1)*fn, len(x))] for k in range(len(env)) if keep_frames[k]])
    # 首尾留 0.15 秒
    lead = int(0.15 * sr)
    lead_sil = np.zeros(lead, dtype='float32')
    return np.concatenate([lead_sil, x2, lead_sil])
pairs = []
for r in samp:
    x, sr = sf.read(r['wav'])
    if x.ndim > 1: x = x.mean(1)
    raw = os.path.join(OUT, r['id'] + '-raw.wav'); sf.write(raw, x.astype('float32'), sr)
    tr = os.path.join(OUT, r['id'] + '-trim.wav'); sf.write(tr, trim(x.astype('float32'), sr), sr)
    pairs.append({'id': 'raw-' + r['id'], 'wav': raw, 'text': r['text']})
    pairs.append({'id': 'trim-' + r['id'], 'wav': tr, 'text': r['text']})
with open(os.path.join(OUT, 'pairs.jsonl'), 'w', encoding='utf-8') as f:
    for p in pairs: f.write(json.dumps(p, ensure_ascii=False) + '\n')
print('ok', len(pairs))
