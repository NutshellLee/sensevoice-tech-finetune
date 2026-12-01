# -*- coding: utf-8 -*-
"""对指定 epoch 在更大子集上复核 CER。"""
import json, os, re, sys, time, unicodedata, shutil
import numpy as np
from funasr import AutoModel
RUN = sys.argv[1]; EPOCHS = sys.argv[2].split(','); PAIRS = sys.argv[3]; LIMIT = int(sys.argv[4])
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
stage = os.path.join(os.path.dirname(RUN), '._scan_stage2'); os.makedirs(stage, exist_ok=True)
cache = r'C:\Users\Administrator\.cache\modelscope\models\iic--SenseVoiceSmall\snapshots\master'
for f in ('tokens.json', 'chn_jpn_yue_eng_ko_spectok.bpe.model', 'am.mvn'):
    shutil.copy2(os.path.join(cache, f), os.path.join(stage, f))
cfg = open(os.path.join(RUN, 'config.yaml'), encoding='utf-8').read()
cfg = '\n'.join(l for l in cfg.splitlines() if not l.strip().startswith(('init_param:', 'output_dir:'))) + '\n'
open(os.path.join(stage, 'config.yaml'), 'w', encoding='utf-8').write(cfg)
rows = []
for e in EPOCHS:
    ck = f'model.pt.ep{e}'
    tgt = os.path.join(stage, 'model.pt')
    if os.path.exists(tgt): os.remove(tgt)
    os.link(os.path.join(RUN, ck), tgt)
    m = AutoModel(model=stage, device='cuda:0', disable_update=True)
    err = ln = 0
    for it in items:
        r = m.generate(input=it.get('wav') or it.get('source'), cache={}, language='zh', use_itn=False, batch_size_s=60)
        hyp = norm(TAG.sub('', r[0]['text'])) if r else ''
        ref = norm(TAG.sub('', it.get('text') or it.get('ref')))
        err += ed(hyp, ref); ln += max(1, len(ref))
    del m
    rows.append({'ep': int(e), 'n': len(items), 'cer': round(err/max(1, ln), 4)})
    print(json.dumps(rows[-1]), flush=True)
json.dump(rows, open(os.path.join(os.path.dirname(RUN), 'tmp', 'scan-sv7-1000.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
