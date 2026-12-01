# -*- coding: utf-8 -*-
"""平均指定 epoch 权重，并在混合 1000 条上评三套 CER。
用法: python avg3.py <run_dir> <epochs_comma> <tag>
"""
import json, os, re, sys, unicodedata, shutil
import torch
from funasr import AutoModel
RUN, EPS, TAG = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
ROOT = r'D:\Study\asr-finetune\tmp'
SETS = [('aishell', os.path.join(ROOT, 'subset-aishell-500.jsonl'), 500, 0.0295),
        ('cs', os.path.join(ROOT, 'subset-cs-250.jsonl'), 250, 0.0798),
        ('scene', os.path.join(ROOT, 'subset-scene-250.jsonl'), 250, 0.1051)]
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
    d = torch.load(os.path.join(RUN, f'model.pt.ep{e}'), map_location='cpu', weights_only=False)
    sd = d.get('state_dict', d) if isinstance(d, dict) else d
    if acc is None:
        acc = {k: v.float().clone() for k, v in sd.items() if torch.is_tensor(v)}
        meta = {k: v for k, v in d.items() if k != 'state_dict'}
    else:
        for k in acc:
            if k in sd: acc[k] += sd[k].float()
    n += 1; del d, sd
for k in acc: acc[k] /= n
torch.save({**meta, 'state_dict': acc}, os.path.join(stage, 'model.pt'))
del acc
m = AutoModel(model=stage, device='cuda:0', disable_update=True)
rec = {'tag': TAG, 'epochs': EPS}
scores = []
for name, path, cnt, base in SETS:
    items = [json.loads(l) for l in open(path, encoding='utf-8') if l.strip()][:cnt]
    err = ln = 0
    for it in items:
        r = m.generate(input=it.get('wav') or it.get('source'), cache={}, language='zh', use_itn=False, batch_size_s=60)
        hyp = norm(TAGRE.sub('', r[0]['text'])) if r else ''
        ref = norm(TAGRE.sub('', it.get('text') or it.get('ref')))
        err += ed(hyp, ref); ln += max(1, len(ref))
    cer = err / max(1, ln)
    rec[name] = round(cer, 4); scores.append((base - cer) / base)
rec['score'] = round(sum(scores)/len(scores), 4)
print(json.dumps(rec), flush=True)
