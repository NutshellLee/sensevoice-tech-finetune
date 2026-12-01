# -*- coding: utf-8 -*-
"""第 2 档数据装配 v3：合成 4200（含技术词库）+ CS 3600 + AISHELL 朗读 4200，验证 600。
v2 的 CS 只取到 3000（池子只有 3000 且与已用集合有交集），v3 改用 train-4200 池取 3600。
用法: python build-tier2-v3.py
"""
import json, os, random
ROOT = r'D:\Study\asr-finetune'
DS = r'D:\Study\datasets\aishell'
random.seed(20261203)

synth = []
tech = [json.loads(l) for l in open(os.path.join(ROOT,'01-sentences','tech-bank.jsonl'), encoding='utf-8') if l.strip()]
for o in tech:
    for eng, base in (('gpt-sovits','wav-tech'), ('index-tts','wav-tech')):
        p = os.path.join(ROOT,'02-tts',base,eng,o['id']+'.wav')
        if os.path.exists(p):
            synth.append({'id':'tech-'+o['id'],'wav':p,'text':o['text_label'],'src':'synth'}); break
plain = []
for man, base in (('train-manifest.jsonl','wav'), ('train2-manifest.jsonl','wav-train2')):
    p = os.path.join(ROOT,'01-sentences',man)
    for line in open(p, encoding='utf-8'):
        if not line.strip(): continue
        o = json.loads(line)
        for eng in ('gpt-sovits','index-tts'):
            w = os.path.join(ROOT,'02-tts',base,eng,o['id']+'.wav')
            if os.path.exists(w):
                plain.append({'id':'syn-'+o['id'],'wav':w,'text':o['text_label'],'src':'synth'}); break
random.shuffle(plain)
need = max(0, 4200 - len(synth))
synth += plain[:need]
tech_in_synth = sum(1 for r in synth if r['id'].startswith('tech-'))

trans = {}
for line in open(os.path.join(DS,'aishell_transcript_v0.8.txt'), encoding='utf-8'):
    parts = line.strip().split(' ', 1)
    if len(parts) == 2: trans[parts[0]] = parts[1].replace(' ','')
import soundfile as sf
wavs = []
for root, _, files in os.walk(os.path.join(DS,'wav')):
    for f in files:
        if f.endswith('.wav'): wavs.append(os.path.join(root,f))
random.shuffle(wavs)
read = []
for w in wavs:
    k = os.path.splitext(os.path.basename(w))[0]
    if k not in trans: continue
    try: info = sf.info(w)
    except Exception: continue
    if 2.0 <= info.duration <= 8.0:
        read.append({'id':'read-'+k,'wav':w,'text':trans[k],'src':'read'})
    if len(read) >= 4200: break

used = set(x.strip() for x in open(os.path.join(ROOT,'03-cs-dialogue','train-1000','list.txt'), encoding='utf-8') if x.strip())
pool = [json.loads(l) for l in open(os.path.join(ROOT,'03-cs-dialogue','train-4200','items.jsonl'), encoding='utf-8') if l.strip()]
pool = [x for x in pool if x['id'] not in used]
random.shuffle(pool)
if len(pool) < 3600:
    raise SystemExit('CS pool short: %d' % len(pool))
cs = [{'id':'cs-'+x['id'],'wav':x['p'],'text':x['txt'],'src':'cs'} for x in pool[:3600]]

rows = synth + read + cs
random.shuffle(rows)
val = []
for src, n in (('synth',200),('read',200),('cs',200)):
    part = [r for r in rows if r['src']==src][:n]
    val += part
vids = set(r['id'] for r in val)
train = [r for r in rows if r['id'] not in vids]
out = os.path.join(ROOT,'04-train-data')
def dump(name, part):
    with open(os.path.join(out,name),'w',encoding='utf-8') as f:
        for r in part: f.write(json.dumps({'id':r['id'],'wav':r['wav'],'text':r['text'],'src':r['src']}, ensure_ascii=False)+'\n')
dump('train2.jsonl', train); dump('val2.jsonl', val)
eng = lambda r: 1 if len(''.join(c for c in r['text'] if c.isalpha())) >= 2 else 0
syn_eng = sum(eng(r) for r in synth)
print(json.dumps({'total':len(rows),'synth':len(synth),'techInSynth':tech_in_synth,'read':len(read),'cs':len(cs),
  'train':len(train),'val':len(val),'synthEngPct':round(syn_eng/len(synth)*100,1),
  'csEngPct':round(sum(eng(r) for r in cs)/len(cs)*100,1)}, ensure_ascii=False))
