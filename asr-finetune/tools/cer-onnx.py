# -*- coding: utf-8 -*-
"""用 funasr_onnx 导出模型跑 CER（CPU），口径与 asr-eval.py 一致：去标点空白、小写、编辑距离。
用法: python cer-onnx.py <model_dir> <pairs.jsonl> <out.json> [limit]
"""
import json, re, sys, time, unicodedata
sys.path.insert(0, r'D:\Study\funasr\runtime\python\onnxruntime')
from funasr_onnx import SenseVoiceSmall

MODEL, PAIRS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 0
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
m = SenseVoiceSmall(model_dir=MODEL, batch_size=1, device_id='-1')
tot_err = tot_len = 0
t0 = time.time()
rows = []
for i, it in enumerate(items, 1):
    res = m([it['wav']], language='auto', use_itn=False, batch_size=1)
    raw = res[0]; text = raw['text'] if isinstance(raw, dict) else str(raw)
    hyp = norm(TAG.sub('', text)); ref = norm(it['text'])
    d = ed(hyp, ref)
    tot_err += d; tot_len += max(1, len(ref))
    rows.append({'id': it['id'], 'ref': ref, 'hyp': hyp, 'edit': d, 'len': len(ref)})
    if i % 500 == 0:
        print(f'progress {i}/{len(items)} cer={tot_err/max(1,tot_len):.4f}', flush=True)
res = {'n': len(items), 'cer': round(tot_err/max(1,tot_len), 4), 'totErr': tot_err, 'totLen': tot_len,
       'elapsedSec': round(time.time()-t0, 1), 'model': MODEL}
json.dump({'summary': res, 'rows': rows}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
