# -*- coding: utf-8 -*-
"""把 48k/其他采样率的 wav 统一重采样成 16k 单声道。
用法: python resample-16k.py <src_dir> <dst_dir>
"""
import sys, os, json
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
n_ok = n_skip = 0
for name in sorted(os.listdir(src)):
    if not name.endswith('.wav'):
        continue
    out = os.path.join(dst, name)
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        n_skip += 1
        continue
    x, sr = sf.read(os.path.join(src, name))
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != 16000:
        from math import gcd
        g = gcd(int(sr), 16000)
        x = resample_poly(x, 16000 // g, int(sr) // g)
    sf.write(out, x.astype(np.float32), 16000)
    n_ok += 1
print(json.dumps({'src': src, 'dst': dst, 'converted': n_ok, 'skipped': n_skip}, ensure_ascii=False))
