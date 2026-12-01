# -*- coding: utf-8 -*-
"""按计划 7.2：对每个 epoch 在固定混合子集上评三套 CER 并打分。
用法: python scan-mixed.py <run_dir> <out.json>
"""
import json, os, re, sys, time, unicodedata, shutil
import torch
from funasr import AutoModel

RUN, OUT = sys.argv[1], sys.argv[2]
ROOT = r'D:\Study\asr-finetune\tmp'
SETS = [('aishell', os.path.join(ROOT, 'subset-aishell-500.jsonl'), 500, 0.0295),
        ('cs', os.path.join(ROOT, 'subset-cs-250.jsonl'), 250, 0.0798),
        ('scene', os.path.join(ROOT, 'subset-scene-250.jsonl'), 250, 0.1051)]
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
data = {}
for name, path, n, base in SETS:
    data[name] = [json.loads(l) for l in open(path, encoding='utf-8') if l.strip()][:n]

stage = os.path.join(os.path.dirname(RUN), '._mixed_stage')
os.makedirs(stage, exist_ok=True)
cache = r'C:\Users\Administrator\.cache\modelscope\models\iic--SenseVoiceSmall\snapshots\master'
for f in ('tokens.json', 'chn_jpn_yue_eng_ko_spectok.bpe.model', 'am.mvn'):
    shutil.copy2(os.path.join(cache, f), os.path.join(stage, f))
cfg = open(os.path.join(RUN, 'config.yaml'), encoding='utf-8').read()
cfg = '\n'.join(l for l in cfg.splitlines() if not l.strip().startswith(('init_param:', 'output_dir:'))) + '\n'
open(os.path.join(stage, 'config.yaml'), 'w', encoding='utf-8').write(cfg)

ckpts = sorted([f for f in os.listdir(RUN) if re.fullmatch(r'model\.pt\.ep\d+', f)],
               key=lambda s: int(s.rsplit('ep', 1)[1]))
rows = []
for c in ckpts:
    ep = int(c.rsplit('ep', 1)[1])
    tgt = os.path.join(stage, 'model.pt')
    if os.path.exists(tgt): os.remove(tgt)
    os.link(os.path.join(RUN, c), tgt)
    m = AutoModel(model=stage, device='cuda:0', disable_update=True)
    rec = {'ep': ep}
    scores = []
    for name, path, n, base in SETS:
        err = ln = 0
        for it in data[name]:
            r = m.generate(input=it.get('wav') or it.get('source'), cache={}, language='zh', use_itn=False, batch_size_s=60)
            hyp = norm(TAG.sub('', r[0]['text'])) if r else ''
            ref = norm(TAG.sub('', it.get('text') or it.get('ref')))
            err += ed(hyp, ref); ln += max(1, len(ref))
        cer = err / max(1, ln)
        rec[name] = round(cer, 4)
        scores.append((base - cer) / base)
    rec['score'] = round(sum(scores) / len(scores), 4)
    del m
    rows.append(rec)
    print(json.dumps(rec), flush=True)
json.dump(rows, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
best = max(rows, key=lambda r: r['score'])
print('BEST', json.dumps(best))
