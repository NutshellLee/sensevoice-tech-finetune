# -*- coding: utf-8 -*-
"""批次收尾：停顿整理（原地）+ 四项质检 + 合并清单。
用法: python process-batch.py <wav_dir> <meta.jsonl> <report.json>
先把 wav 原地做停顿整理（内部超过 0.7 秒压到 0.35 秒，首尾留 0.15 秒），再跑质检。
"""
import sys, os, json, tempfile, shutil
import numpy as np, soundfile as sf

wav_dir, meta_path, report_path = sys.argv[1], sys.argv[2], sys.argv[3]
THR, FRAME = 0.0056, 0.02

def trim(x, sr):
    frame = max(1, int(FRAME*sr)); n = len(x)//frame
    if n == 0: return x
    rms = np.sqrt(np.mean(x[:n*frame].reshape(n, frame)**2, axis=1))
    silent = rms < THR
    segs, i = [], 0
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]: j += 1
            segs.append((i, j)); i = j
        else:
            i += 1
    keep, last = [], 0
    for (a, b) in segs:
        keep.append(x[last*frame:a*frame])
        dur = (b-a)*FRAME
        if a == 0 or b == n:
            keep.append(np.zeros(int(0.15*sr), dtype=x.dtype))
        elif dur > 0.7:
            keep.append(np.zeros(int(0.35*sr), dtype=x.dtype))
        else:
            keep.append(x[a*frame:b*frame])
        last = b
    keep.append(x[last*frame:])
    return np.concatenate(keep) if keep else x

def max_silence(x, sr):
    frame = max(1, int(FRAME*sr)); n = len(x)//frame
    if n == 0: return 0.0
    rms = np.sqrt(np.mean(x[:n*frame].reshape(n, frame)**2, axis=1))
    silent = rms < THR; best = cur = 0
    for s in silent:
        cur = cur+1 if s else 0; best = max(best, cur)
    return best*FRAME

meta = {}
for line in open(meta_path, encoding="utf-8"):
    if line.strip():
        o = json.loads(line); meta[o["id"]] = o

trimmed = 0
for fid in meta:
    p = os.path.join(wav_dir, fid + ".wav")
    if not os.path.exists(p): continue
    x, sr = sf.read(p)
    if x.ndim > 1: x = x.mean(1)
    y = trim(x, sr)
    tmp = p + ".tmp.wav"
    sf.write(tmp, y.astype(np.float32), sr)
    os.replace(tmp, p)
    trimmed += 1

res = {"total": 0, "pass": 0, "fail": {}, "failed": []}
for fid, o in meta.items():
    p = os.path.join(wav_dir, fid + ".wav")
    if not os.path.exists(p): continue
    res["total"] += 1
    x, sr = sf.read(p)
    if x.ndim > 1: x = x.mean(1)
    dur = len(x)/sr
    c = max(1, len([ch for ch in o.get("text", "") if not ch.isspace()]))
    ratio = dur/c
    reasons = []
    if not (0.15 <= ratio <= 0.35): reasons.append("duration")
    if dur < 0.3 or (len(x) and np.max(np.abs(x)) == 0): reasons.append("empty")
    if max_silence(x, sr) >= 0.8: reasons.append("silence")
    if len(x) and np.mean(np.abs(x) >= 0.999) > 0.001: reasons.append("clip")
    if reasons:
        for r in reasons: res["fail"][r] = res["fail"].get(r, 0) + 1
        if len(res["failed"]) < 200: res["failed"].append({"id": fid, "reasons": reasons})
    else:
        res["pass"] += 1
res["trimmed"] = trimmed
res["failTotal"] = res["total"] - res["pass"]
res["failRate"] = round(res["failTotal"]/res["total"], 4) if res["total"] else 0
json.dump(res, open(report_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: res[k] for k in ("trimmed","total","pass","failTotal","failRate","fail")}, ensure_ascii=False))
