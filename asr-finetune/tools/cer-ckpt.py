# -*- coding: utf-8 -*-
"""不导出 ONNX，直接加载 FunASR checkpoint 在固定测试集上算 CER。
用法: python cer-ckpt.py <run_dir> <ckpt_file> <pairs.jsonl> <out.json> [limit]
run_dir 需有 config.yaml 和 tokens.json；ckpt_file 为 model.pt.epN。
"""
import json, os, re, sys, time, unicodedata
import numpy as np, soundfile as sf
from funasr import AutoModel

RUN, CKPT, PAIRS, OUT = sys.argv[1:5]
LIMIT = int(sys.argv[5]) if len(sys.argv) > 5 else 0
TAG = re.compile(r'<\|[^|]*\|>')

def norm(s):
    s = unicodedata.normalize('NFKC', s)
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
if LIMIT: items = items[:LIMIT]
model = AutoModel(model=RUN, device='cuda:0', disable_update=True)
try:
    model.load_ckpt(CKPT)
except Exception as e:
    print('load_ckpt fallback', e)
t0 = time.time()
err = ln = 0
for it in items:
    r = model.generate(input=it['source'] if 'source' in it else it['wav'], cache={}, language='zh', use_itn=False, batch_size_s=60)
    hyp = norm(TAG.sub('', r[0]['text'])) if r else ''
    ref = norm(TAG.sub('', it['text'] if 'text' in it else it['ref']))
    err += ed(hyp, ref); ln += max(1, len(ref))
cer = err / max(1, ln)
json.dump({'n': len(items), 'cer': round(cer, 4), 'totErr': err, 'totLen': ln, 'elapsedSec': round(time.time()-t0, 1)}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print(json.dumps({'n': len(items), 'cer': round(cer, 4)}))
