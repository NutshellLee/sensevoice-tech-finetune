# -*- coding: utf-8 -*-
"""音频质检，按计划第 6 节四项规则逐条判定。
用法: python qc-audio.py <wav_dir> <meta.jsonl> <out.json>
判据:
  时长匹配: seconds / chars 落在 0.15 到 0.35 之外算不合格
  长静音:   任一连续 0.8 秒以上低于 -45 dBFS 的段算不合格
  空音频:   时长 < 0.3 秒或全零算不合格
  削波:     |x| >= 0.999 的采样占比超过 0.1% 算不合格
chars 口径: 去掉空白与标点后的字符数。
"""
import sys, json, re, unicodedata, os
import numpy as np
import soundfile as sf

wav_dir, meta_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

def chars_of(t):
    return sum(1 for ch in t if not ch.isspace() and unicodedata.category(ch)[0] != 'P')

def max_silence(x, sr):
    frame = max(1, int(0.02 * sr))
    n = len(x) // frame
    if n == 0:
        return 0.0
    rms = np.sqrt(np.mean(x[:n * frame].reshape(n, frame) ** 2, axis=1))
    silent = rms < 0.0056  # -45 dBFS
    best = cur = 0
    for s in silent:
        cur = cur + 1 if s else 0
        best = max(best, cur)
    return best * 0.02

meta = {}
with open(meta_path, encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        o = json.loads(line)
        meta[o['id']] = o

res = {'total': 0, 'pass': 0, 'fail': {}, 'failed': [], 'sr_seen': {}}
for fid, o in meta.items():
    p = os.path.join(wav_dir, fid + '.wav')
    if not os.path.exists(p):
        continue
    res['total'] += 1
    x, sr = sf.read(p)
    if x.ndim > 1:
        x = x.mean(axis=1)
    dur = len(x) / sr
    res['sr_seen'][str(sr)] = res['sr_seen'].get(str(sr), 0) + 1
    c = max(1, chars_of(o.get('text', '')))
    ratio = dur / c
    reasons = []
    if not (0.15 <= ratio <= 0.35):
        reasons.append('duration')
    if dur < 0.3 or (len(x) > 0 and np.max(np.abs(x)) == 0):
        reasons.append('empty')
    if max_silence(x, sr) >= 0.8:
        reasons.append('silence')
    if len(x) > 0 and np.mean(np.abs(x) >= 0.999) > 0.001:
        reasons.append('clip')
    if reasons:
        for r in reasons:
            res['fail'][r] = res['fail'].get(r, 0) + 1
        if len(res['failed']) < 100000:
            res['failed'].append({'id': fid, 'reasons': reasons, 'seconds': round(dur, 3), 'chars': c, 'ratio': round(ratio, 3)})
    else:
        res['pass'] += 1

res['fail_total'] = res['total'] - res['pass']
res['fail_rate'] = round(res['fail_total'] / res['total'], 4) if res['total'] else 0
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print(json.dumps({'total': res['total'], 'pass': res['pass'], 'fail': res['fail_total'],
                  'fail_rate': res['fail_rate'], 'byReason': res['fail'], 'sr': res['sr_seen']}, ensure_ascii=False))
