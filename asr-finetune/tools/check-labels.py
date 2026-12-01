# -*- coding: utf-8 -*-
"""用基线 sherpa 模型转写训练集样本，和训练标签算 CER，估计标签噪声。
用法: python check-labels.py <pairs.jsonl> <model> <tokens> <out.json> [limit]
"""
import json, re, sys, random, unicodedata
import numpy as np, soundfile as sf, sherpa_onnx

PAIRS, MODEL, TOKENS, OUT = sys.argv[1:5]
LIMIT = int(sys.argv[5]) if len(sys.argv) > 5 else 300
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

items = [json.loads(l) for l in open(PAIRS, encoding='utf-8') if l.strip()]
random.seed(7); random.shuffle(items); items = items[:LIMIT]
rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=MODEL, tokens=TOKENS, num_threads=4, use_itn=False, language="zh")
rows = []
for it in items:
    x, sr = sf.read(it['source'])
    if x.ndim > 1: x = x.mean(1)
    st = rec.create_stream(); st.accept_waveform(sr, x.astype('float32')); rec.decode_stream(st)
    hyp = norm(TAG.sub('', st.result.text)); ref = norm(it['target'])
    rows.append({'key': it['key'], 'ref': ref, 'hyp': hyp, 'edit': ed(hyp, ref), 'len': max(1, len(ref)),
                 'src': 'cs' if it['key'].startswith('ZH-') else 'synth'})
tot = sum(r['edit'] for r in rows); ln = sum(r['len'] for r in rows)
res = {'n': len(rows), 'cer': round(tot/max(1,ln), 4)}
for s in ('cs', 'synth'):
    part = [r for r in rows if r['src'] == s]
    res[s] = {'n': len(part), 'cer': round(sum(r['edit'] for r in part)/max(1, sum(r['len'] for r in part)), 4)}
json.dump({'summary': res, 'rows': rows}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
