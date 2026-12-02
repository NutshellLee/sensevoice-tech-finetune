# -*- coding: utf-8 -*-
"""第 2 档数据装配 v6（GPT 加回、合成 4350 / CS 4650 / 朗读 3000，2026-12-02 用户定）（2026-12-02）：只改 CS 选句，合成与朗读不动。
CS 3600 条按测试集 500 条的拉丁字占比分布分桶抽样（bin 0.1 宽），贴近测试的英文浓度。
其余同 v3：合成 4200（含技术词库）+ AISHELL 朗读 4200，验证 600（三类各 200）。
"""
import json, os, random, collections, pathlib
ROOT = r'D:\Study\asr-finetune'
DS = r'D:\Study\datasets\aishell'
CSWAV = r'D:\Study\asr-test\cs-dialogue\short_wav'
IDX = r'D:\Study\asr-test\cs-dialogue-index'
random.seed(20261204)

synth = []
tech = [json.loads(l) for l in open(os.path.join(ROOT,'01-sentences','tech-bank.jsonl'), encoding='utf-8') if l.strip()]
for o in tech:
    for base, eng in (('wav-tech','gpt-sovits'), ('wav-tech','index-tts'), ('wav-index-fill-trim','')):
        p = os.path.join(ROOT,'02-tts',base,eng,o['id']+'.wav') if eng else os.path.join(ROOT,'02-tts',base,o['id']+'.wav')
        if os.path.exists(p):
            synth.append({'id':'tech-'+o['id'],'wav':p,'text':o['text_label'],'src':'synth'}); break
plain = []
seen_plain = set()
for man, base in (('train2-manifest.jsonl','wav-train2'), ('train-manifest.jsonl','wav')):
    p = os.path.join(ROOT,'01-sentences',man)
    for line in open(p, encoding='utf-8'):
        if not line.strip(): continue
        o = json.loads(line)
        if o['id'] in seen_plain: continue
        for base2, eng in ((base,'gpt-sovits'), (base,'index-tts'), ('wav-index-fill-trim','')):
            w = os.path.join(ROOT,'02-tts',base2,eng,o['id']+'.wav') if eng else os.path.join(ROOT,'02-tts',base2,o['id']+'.wav')
            if os.path.exists(w):
                seen_plain.add(o['id'])
                plain.append({'id':'syn-'+o['id'],'wav':w,'text':o['text_label'],'src':'synth'}); break
random.shuffle(plain)
need = max(0, 4350 - len(synth))
synth += plain[:need]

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
    if len(read) >= 3000: break

def strip_tags(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '<':
            j = s.find('>', i)
            if j > i and (j - i) <= 8:
                i = j + 1; continue
        out.append(s[i]); i += 1
    return ''.join(out).replace(' ', '')
def latin(s): return sum(1 for c in s if c.isascii() and c.isalpha()) / max(1, len(s))
def binof(x):
    i = min(9, int(x * 10))
    return f'{i/10:.1f}'
wavmap = {p.stem: str(p) for p in pathlib.Path(CSWAV).rglob('*.wav')}
ids = set(wavmap)
used = {x.strip() for x in open(os.path.join(ROOT,'03-cs-dialogue','train-1000','list.txt'), encoding='utf-8') if x.strip()}
test = {x.strip() for x in open(os.path.join(ROOT,'05-test','cs-dialogue-test','list.txt'), encoding='utf-8') if x.strip()}
pool = []
for line in open(os.path.join(IDX, 'train_text.txt'), encoding='utf-8'):
    if not line.strip(): continue
    parts = line.strip().split(' ', 1)
    if len(parts) < 2: continue
    cid, txt = parts
    if cid in used or cid in test or cid not in ids: continue
    t = strip_tags(txt)
    if not t: continue
    pool.append({'id': cid, 'txt': t, 'p': wavmap[cid]})
testp = [json.loads(l) for l in open(os.path.join(ROOT,'tmp','cs-en-pairs.jsonl'), encoding='utf-8') if l.strip()]
tc = collections.Counter(binof(latin(r['text'])) for r in testp)
by_bin = collections.defaultdict(list)
for r in pool: by_bin[binof(latin(r['txt']))].append(r)
for k in by_bin: random.shuffle(by_bin[k])
cs = []
for k in [f'{i/10:.1f}' for i in range(10)]:
    want = round(4650 * tc.get(k, 0) / len(testp))
    take = by_bin[k][:want]
    if len(take) < want:
        raise SystemExit('bin %s short %d < %d' % (k, len(take), want))
    cs += [{'id': 'cs-' + x['id'], 'wav': x['p'], 'text': x['txt'], 'src': 'cs'} for x in take]
while len(cs) < 4650:
    k = '0.9'; extra = by_bin[k][len(cs):]
    cs.append({'id': 'cs-' + extra[0]['id'], 'wav': extra[0]['p'], 'text': extra[0]['txt'], 'src': 'cs'})
cs = cs[:4650]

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
def eng(r):
    return 1 if len([c for c in r['text'] if c.isalpha()]) >= 2 else 0
print(json.dumps({'total':len(rows),'synth':len(synth),'read':len(read),'cs':len(cs),
  'train':len(train),'val':len(val),'csEngPct':round(sum(eng(r) for r in cs)/len(cs)*100,1),
  'csLatinMean':round(sum(latin(r['text']) for r in cs)/len(cs),3)}, ensure_ascii=False))