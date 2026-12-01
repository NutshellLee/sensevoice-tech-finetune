# -*- coding: utf-8 -*-
"""按计划 7.2.3 平均指定 epoch 权重（只平均 state_dict，不评测）。
用法: python avg-only.py <run_dir> <epochs_comma> <tag>
"""
import os, sys, shutil
import torch
RUN, EPS, TAG = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
stage = os.path.join(os.path.dirname(RUN), f'._avg_{TAG}')
os.makedirs(stage, exist_ok=True)
cache = r'C:\Users\Administrator\.cache\modelscope\models\iic--SenseVoiceSmall\snapshots\master'
for f in ('tokens.json', 'chn_jpn_yue_eng_ko_spectok.bpe.model', 'am.mvn'):
    shutil.copy2(os.path.join(cache, f), os.path.join(stage, f))
cfg = open(os.path.join(RUN, 'config.yaml'), encoding='utf-8').read()
cfg = '\n'.join(l for l in cfg.splitlines() if not l.strip().startswith(('init_param:', 'output_dir:'))) + '\n'
open(os.path.join(stage, 'config.yaml'), 'w', encoding='utf-8').write(cfg)
acc = None; n = 0; meta = None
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
print(TAG, 'epochs', EPS, 'tensors', len(acc), 'size MB', round(os.path.getsize(os.path.join(stage,'model.pt'))/1e6,1))
