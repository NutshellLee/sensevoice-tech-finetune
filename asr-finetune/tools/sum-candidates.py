# -*- coding: utf-8 -*-
"""汇总候选三套全量结果。用法: python sum-candidates.py <tag> [tag...]"""
import json, os, sys
T = 'D:/Study/asr-finetune/tmp'
print('tag	AISHELL	CS	场景	最差项距门槛')
lines = []
for tag in sys.argv[1:]:
    row = [tag]
    cers = {}
    for name in ('aishell', 'cs', 'scene'):
        p = os.path.join(T, 'sherpa-' + name + '-' + tag + '.json')
        if os.path.exists(p):
            d = json.load(open(p, encoding='utf-8'))
            cers[name] = d['summary']['cer']
            row.append(f"{d['summary']['cer']*100:.2f}%")
        else:
            row.append('—')
    gates = {'aishell': 0.0325, 'cs': 0.085, 'scene': 0.0736}
    diffs = [gates[k] - cers[k] for k in cers if k in gates]
    row.append(f"{max(diffs)*100:+.2f}点" if diffs else '—')
    lines.append('	'.join(row))
print('
'.join(lines))
