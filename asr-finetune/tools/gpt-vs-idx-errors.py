# -*- coding: utf-8 -*-
"""同一张场景测试集里，GPT 与 index 两半的误差构成对比。"""
import json, re, collections
T = 'D:/Study/asr-finetune'
ps = {json.loads(l)['id']: json.loads(l) for l in open(T + '/tmp/scene-pairs.jsonl', encoding='utf-8') if l.strip()}
base = json.load(open(T + '/tmp/base-scene.json', encoding='utf-8'))['rows']
def eng(i): return 'gpt' if 'gpt-sovits' in ps[i]['wav'] else 'index'
def feat(r):
    f = []
    if re.search(r'[a-z]', r): f.append('英文')
    if re.search(r'[0-9]', r): f.append('数字')
    if not f: f.append('纯中文')
    return '+'.join(f)
agg = collections.defaultdict(lambda: [0,0,0])
for r in base:
    e = eng(r['id']); f = feat(r['ref'])
    a = agg[(e,f)]
    a[0]+=r['edit']; a[1]+=r['len']; a[2]+=1
for k in sorted(agg):
    a = agg[k]
    print(k[0], k[1], 'n', a[2], 'CER', round(a[0]/max(1,a[1]),4))
