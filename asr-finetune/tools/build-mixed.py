# -*- coding: utf-8 -*-
"""按合成不超过 50% 的合规配比建第 1 档混合训练集：
合成 1982 + CS 850 + AISHELL 朗读 1200 = 4032（合成 49.2%），验证集 300 从三类各抽。
用法: python build-mixed.py
"""
import json, os, random
ROOT = r'D:\Study\asr-finetune'
rows = []
for line in open(os.path.join(ROOT, 'tmp', 'train-synth-manifest.jsonl'), encoding='utf-8'):
    if line.strip():
        o = json.loads(line); rows.append({'id': o['id'], 'wav': o['wav'], 'text': o['text_label'], 'src': 'synth'})
for line in open(os.path.join(ROOT, '03-cs-dialogue', 'train-1000', 'items.jsonl'), encoding='utf-8'):
    if line.strip():
        o = json.loads(line); rows.append({'id': o['id'], 'wav': o['wav'], 'text': o['text'], 'src': 'cs'})
read = [json.loads(l) for l in open(os.path.join(ROOT, '03-aishell-read', 'items.jsonl'), encoding='utf-8') if l.strip()]
random.seed(31); random.shuffle(read)
for r in read[:1600]:
    rows.append({'id': r['id'], 'wav': r['wav'], 'text': r['text'], 'src': 'read'})
syn = [r for r in rows if r['src'] == 'synth']; cs = [r for r in rows if r['src'] == 'cs']; rd = [r for r in rows if r['src'] == 'read']
random.shuffle(syn); random.shuffle(cs); random.shuffle(rd)
val = syn[:100] + cs[:100] + rd[:100]
vids = {r['id'] for r in val}
train = [r for r in rows if r['id'] not in vids]
L = os.path.join(ROOT, '04-train-data', 'list4'); os.makedirs(L, exist_ok=True)
def build(name, part):
    b = os.path.join(L, name)
    with open(b+'_wav.scp','w',encoding='utf-8') as f1, open(b+'_text.txt','w',encoding='utf-8') as f2, \
         open(b+'_lang.txt','w',encoding='utf-8') as f3, open(b+'_emo.txt','w',encoding='utf-8') as f4, \
         open(b+'_event.txt','w',encoding='utf-8') as f5:
        for r in part:
            f1.write(f"{r['id']} {r['wav']}\n"); f2.write(f"{r['id']} {r['text']}\n")
            f3.write(f"{r['id']} <|zh|>\n"); f4.write(f"{r['id']} <|NEUTRAL|>\n"); f5.write(f"{r['id']} <|Speech|>\n")
build('train', train); build('val', val)
n = len(train)
print(json.dumps({'train': n, 'val': len(val),
  'synthPct': round(sum(1 for r in train if r['src']=='synth')/n*100, 1),
  'csPct': round(sum(1 for r in train if r['src']=='cs')/n*100, 1),
  'readPct': round(sum(1 for r in train if r['src']=='read')/n*100, 1)}, ensure_ascii=False))