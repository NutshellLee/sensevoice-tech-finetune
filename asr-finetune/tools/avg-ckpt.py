# -*- coding: utf-8 -*-
"""按组合平均多个 checkpoint 的权重，并在固定子集上算 CER。
用法: python avg-ckpt.py <run_dir> <epochs_comma> <tag> <pairs> <limit>
"""
import json, os, re, sys, time, unicodedata, shutil
import torch
from funasr import AutoModel

RUN, EPS, TAG, PAIRS, LIMIT = sys.argv[1], sys.argv[2].split(','), sys.argv[3], sys.argv[4], int(sys.argv[5])
TAGRE = re.compile(r'<\|[^|]*\|>')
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

stage = os.path.join(os.path.dirname(RUN), f'._avg_{TAG}')
os.makedirs(stage, exist_ok=True)
cache = r'C:\Users\Administrator\.cache\modelscope\models\iic--SenseVoiceSmall\snapshots\master'
for f in ('tokens.json', 'chn_jpn_yue_eng_ko_spectok.bpe.model', 'am.mvn'):
    shutil.copy2(os.path.join(cache, f), os.path.join(stage, f))
cfg = open(os.path.join(RUN, 'config.yaml'), encoding='utf-8').read()
cfg = '\n'.join(l for l in cfg.splitlines() if not l.strip().startswith(('init_param:', 'output_dir:'))) + '\n'
open(os.path.join(stage, 'config.yaml'), 'w', encoding='utf-8').write(cfg)

acc = None; n = 0
for e in EPS:
    p = os.path.join(RUN, f'model.pt.ep{e}')
    d = torch.load(p, map_location='cpu', weights_only=False)
    sd = d.get('model', d) if isinstance(d, dict) else d
    if acc is None:
        acc = {k: v.float().clone() for k, v in sd.items() if torch.is_tensor(v)}
    else:
        for k in acc:
            if k in sd: acc[k] += sd[k].float()
    n += 1
    del d, sd
for k in acc: acc[k] /= n
torch.save({'model': acc}, os.path.join(stage, 'model.pt'))
del acc
items = [json.loads(l) for l in open(PAIRS, encoding='utf-8') if l.strip()][:LIMIT]
m = AutoModel(model=stage, device='cuda:0', disable_update=True)
err = ln = 0
for it in items:
    r = m.generate(input=it.get('wav') or it.get('source'), cache={}, language='zh', use_itn=False, batch_size_s=60)
    hyp = norm(TAGRE.sub('', r[0]['text'])) if r else ''
    ref = norm(TAGRE.sub('', it.get('text') or it.get('ref')))
    err += ed(hyp, ref); ln += max(1, len(ref))
print(json.dumps({'tag': TAG, 'epochs': EPS, 'n': len(items), 'cer': round(err/max(1, ln), 4)}), flush=True)
