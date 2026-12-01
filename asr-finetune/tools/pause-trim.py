# -*- coding: utf-8 -*-
"""停顿整理：去掉首尾多余静音，把内部超过阈值的静音压短。
用法: python pause-trim.py <src_dir> <dst_dir> [max_keep_internal] [target_internal]
不改变语音内容，只改静音段长度。
"""
import sys, os, glob, json
import numpy as np, soundfile as sf

src, dst = sys.argv[1], sys.argv[2]
max_keep = float(sys.argv[3]) if len(sys.argv) > 3 else 0.7
target = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
os.makedirs(dst, exist_ok=True)
THR = 0.0056
FRAME = 0.02

def process(x, sr):
    frame = max(1, int(FRAME*sr))
    n = len(x)//frame
    rms = np.sqrt(np.mean(x[:n*frame].reshape(n,frame)**2, axis=1))
    silent = rms < THR
    # 找静音段边界（帧号）
    segs = []
    i = 0
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            segs.append((i, j))
            i = j
        else:
            i += 1
    keep = []
    last = 0
    for (a, b) in segs:
        is_head = (a == 0)
        is_tail = (b == n)
        dur = (b-a)*FRAME
        keep.append(x[last*frame:a*frame])
        if is_head or is_tail:
            keep.append(np.zeros(int(0.15*sr), dtype=x.dtype))
        elif dur > max_keep:
            keep.append(np.zeros(int(target*sr), dtype=x.dtype))
        else:
            keep.append(x[a*frame:b*frame])
        last = b
    keep.append(x[last*frame:])
    y = np.concatenate(keep) if keep else x
    return y.astype(np.float32)

n_ok = 0
for p in sorted(glob.glob(os.path.join(src, '*.wav'))):
    name = os.path.basename(p)
    x, sr = sf.read(p)
    if x.ndim > 1: x = x.mean(1)
    y = process(x, sr)
    sf.write(os.path.join(dst, name), y, sr)
    n_ok += 1
print(json.dumps({'src': src, 'dst': dst, 'files': n_ok, 'maxKeep': max_keep, 'target': target}))
