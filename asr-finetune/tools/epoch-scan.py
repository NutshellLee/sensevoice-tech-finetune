# -*- coding: utf-8 -*-
"""快速扫描一个训练目录的所有 epoch 权重：直接 PyTorch 加载，在小固定集上算 CER。
用法: python epoch-scan.py <run_dir> <pairs.jsonl> <out.json> [limit] [glob]
"""
import json, os, re, sys, time, unicodedata, shutil
import numpy as np, soundfile as sf
from funasr import AutoModel

RUN, PAIRS, OUT = sys.argv[1:4]
LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 200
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

items = [json.loads(l) for l in open(PAIRS, encoding='utf-8') if l.strip()][:LIMIT]
stage = os.path.join(os.path.dirname(RUN), '._scan_stage')
os.makedirs(stage, exist_ok=True)
for f in ('config.yaml', 'tokens.json', 'chn_jpn_yue_eng_ko_spectok.bpe.model', 'am.mvn'):
    src = os.path.join(RUN, f)
    if os.path.exists(src) and not os.path.exists(os.path.join(stage, f)):
        shutil.copy2(src, os.path.join(stage, f))
# 去掉 config 里的 init_param，避免加载缓存里的原始权重
cfg_path = os.path.join(stage, 'config.yaml')
if os.path.exists(cfg_path):
    txt = open(cfg_path, encoding='utf-8').read()
    txt = '\n'.join(l for l in txt.splitlines() if not l.strip().startswith(('init_param:', 'output_dir:'))) + '\n'
    open(cfg_path, 'w', encoding='utf-8').write(txt)
ckpts = sorted([f for f in os.listdir(RUN) if f.startswith('model.pt.ep') and re.search(r'model\.pt\.ep\d+$', f)],
               key=lambda s: int(re.search(r'ep(\d+)$', s).group(1)))
rows = []
for c in ckpts:
    target = os.path.join(stage, 'model.pt')
    if os.path.exists(target): os.remove(target)
    os.link(os.path.join(RUN, c), target)
    t0 = time.time()
    model = AutoModel(model=stage, device='cuda:0', disable_update=True)
    err = ln = 0
    for it in items:
        r = model.generate(input=it.get('wav') or it.get('source'), cache={}, language='zh', use_itn=False, batch_size_s=60)
        hyp = norm(TAG.sub('', r[0]['text'])) if r else ''
        ref = norm(TAG.sub('', it.get('text') or it.get('ref')))
        err += ed(hyp, ref); ln += max(1, len(ref))
    del model
    cer = err / max(1, ln)
    rows.append({'ckpt': c, 'n': len(items), 'cer': round(cer, 4), 'sec': round(time.time()-t0, 1)})
    print(json.dumps(rows[-1]), flush=True)
json.dump(rows, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('BEST', min(rows, key=lambda r: r['cer']))