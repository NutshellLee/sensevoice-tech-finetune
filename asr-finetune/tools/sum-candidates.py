# -*- coding: utf-8 -*-
"""汇总候选三套全量结果。用法: python sum-candidates.py <tag> [tag...]"""
import json, os, sys
T = 'D:/Study/asr-finetune/tmp'
gates = {'aishell': 0.0325, 'cs': 0.085, 'scene': 0.0736}
for tag in sys.argv[1:]:
    parts = []
    cers = {}
    for name in ('aishell', 'cs', 'scene'):
        p = os.path.join(T, 'sherpa-' + name + '-' + tag + '.json')
        if os.path.exists(p):
            d = json.load(open(p, encoding='utf-8'))
            cers[name] = d['summary']['cer']
            parts.append(name + ' ' + format(d['summary']['cer']*100, '.2f') + '%')
        else:
            parts.append(name + ' -')
    diffs = [gates[k] - cers[k] for k in cers if k in gates]
    worst = format(min(diffs)*100, '+.2f') + '点' if diffs else '-'
    print(tag + ' | ' + ' | '.join(parts) + ' | 最差项余量 ' + worst)