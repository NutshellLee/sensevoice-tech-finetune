# -*- coding: utf-8 -*-
"""用 sherpa-onnx 跑 CER（官方口径：CPU、ITN 关）。
用法: python cer-sherpa.py <model.int8.onnx> <tokens.txt> <pairs.jsonl> <out.json> [limit]
"""
import json, re, sys, time, unicodedata
import numpy as np, soundfile as sf
import sherpa_onnx

MODEL, TOKENS, PAIRS, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
LIMIT = int(sys.argv[5]) if len(sys.argv) > 5 else 0
TAG = re.compile(r'<\|[^|]*\|>')

def norm(s):
    s = unicodedata.normalize("NFKC", s)
    return ''.join(ch.lower() for ch in s if not ch.isspace() and unicodedata.category(ch)[0] != 'P')

def ed(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b)+1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j]+1, cur[j-1]+1, prev[j-1] + (ca != cb)))
        prev = cur
    return prev[-1]

rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
    model=MODEL, tokens=TOKENS, num_threads=4, use_itn=False, language="zh", debug=False)
items = [json.loads(l) for l in open(PAIRS, encoding="utf-8") if l.strip()]
if LIMIT: items = items[:LIMIT]
tot_err = tot_len = 0
t0 = time.time()
rows = []
for i, it in enumerate(items, 1):
    x, sr = sf.read(it["wav"])
    if x.ndim > 1: x = x.mean(1)
    st = rec.create_stream()
    st.accept_waveform(sr, x.astype("float32"))
    rec.decode_stream(st)
    hyp = norm(TAG.sub("", st.result.text))
    ref = norm(it["text"])
    d = ed(hyp, ref)
    tot_err += d; tot_len += max(1, len(ref))
    rows.append({"id": it["id"], "ref": ref, "hyp": hyp, "edit": d, "len": len(ref)})
    if i % 1000 == 0:
        print(f"progress {i}/{len(items)} cer={tot_err/max(1,tot_len):.4f}", flush=True)
res = {"n": len(items), "cer": round(tot_err/max(1,tot_len), 4), "totErr": tot_err, "totLen": tot_len,
       "elapsedSec": round(time.time()-t0, 1), "model": MODEL}
json.dump({"summary": res, "rows": rows}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
