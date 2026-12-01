# -*- coding: utf-8 -*-
"""sherpa-onnx 并行 CER，可配线程数与进度输出。
用法: python cer-parallel2.py <model> <tokens> <pairs.jsonl> <out.json> [workers] [limit] [threads]
"""
import json, re, sys, time, unicodedata, os
from multiprocessing import get_context

MODEL, TOKENS, PAIRS, OUT = sys.argv[1:5]
WORKERS = int(sys.argv[5]) if len(sys.argv) > 5 else 4
LIMIT = int(sys.argv[6]) if len(sys.argv) > 6 else 0
THREADS = int(sys.argv[7]) if len(sys.argv) > 7 else 1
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

def worker(args):
    idx, chunk, threads = args
    import soundfile as sf, sherpa_onnx
    rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
        model=MODEL, tokens=TOKENS, num_threads=threads, use_itn=False, language='zh')
    out = []
    for it in chunk:
        wav = it.get('wav') or it.get('source')
        ref = norm(TAG.sub('', it.get('text') or it.get('ref')))
        try:
            x, sr = sf.read(wav)
            if x.ndim > 1: x = x.mean(1)
            st = rec.create_stream(); st.accept_waveform(sr, x.astype('float32')); rec.decode_stream(st)
            hyp = norm(TAG.sub('', st.result.text))
        except Exception:
            hyp = ''
        out.append({'id': it.get('id'), 'ref': ref, 'hyp': hyp, 'edit': ed(hyp, ref), 'len': max(1, len(ref))})
    return idx, out

if __name__ == '__main__':
    items = [json.loads(l) for l in open(PAIRS, encoding='utf-8-sig') if l.strip()]
    if LIMIT: items = items[:LIMIT]
    n = len(items)
    k = max(1, (n + WORKERS - 1) // WORKERS)
    chunks = [(i, items[i:i+k], THREADS) for i in range(0, n, k)]
    t0 = time.time()
    with get_context('spawn').Pool(len(chunks)) as p:
        parts = p.map(worker, chunks)
    rows = [r for _, part in sorted(parts) for r in part]
    err = sum(r['edit'] for r in rows); ln = sum(r['len'] for r in rows)
    summary = {'n': len(rows), 'cer': round(err/max(1, ln), 4), 'totErr': err, 'totLen': ln,
               'elapsedSec': round(time.time()-t0, 1), 'workers': len(chunks), 'threads': THREADS}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({'summary': summary, 'rows': rows}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False), flush=True)
