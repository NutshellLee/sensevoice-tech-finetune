# -*- coding: utf-8 -*-
"""重建训练/验证划分：验证集 800 条（CS 真实 500 + 合成 300），其余进训练。"""
import json, os, random
ROOT = r'D:\Study\asr-finetune'
rows = []
for line in open(os.path.join(ROOT, 'tmp', 'train-synth-manifest.jsonl'), encoding='utf-8'):
    if line.strip():
        o = json.loads(line); o['src'] = 'synth'; rows.append(o)
for line in open(os.path.join(ROOT, '03-cs-dialogue', 'train-1000', 'items.jsonl'), encoding='utf-8'):
    if line.strip():
        o = json.loads(line); rows.append({'id': o['id'], 'wav': o['wav'], 'text_label': o['text'], 'src': 'cs'})
random.seed(20261201)
synth = [r for r in rows if r['src'] == 'synth']; cs = [r for r in rows if r['src'] == 'cs']
random.shuffle(synth); random.shuffle(cs)
val = synth[:300] + cs[:500]
vids = {r['id'] for r in val}
train = [r for r in rows if r['id'] not in vids]
os.makedirs(os.path.join(ROOT, '04-train-data', 'list2'), exist_ok=True)
def build(name, part):
    base = os.path.join(ROOT, '04-train-data', 'list2', name)
    with open(base + '_wav.scp', 'w', encoding='utf-8') as f1, open(base + '_text.txt', 'w', encoding='utf-8') as f2,          open(base + '_lang.txt', 'w', encoding='utf-8') as f3, open(base + '_emo.txt', 'w', encoding='utf-8') as f4,          open(base + '_event.txt', 'w', encoding='utf-8') as f5:
        for r in part:
            f1.write(f"{r['id']} {r['wav']}\n"); f2.write(f"{r['id']} {r['text_label']}\n")
            f3.write(f"{r['id']} <|zh|>\n"); f4.write(f"{r['id']} <|NEUTRAL|>\n"); f5.write(f"{r['id']} <|Speech|>\n")
print(json.dumps({'train': len(train), 'val': len(val), 'valSynth': 300, 'valCs': 500}), flush=True)
build('train', train); build('val', val)
print('lists done')
