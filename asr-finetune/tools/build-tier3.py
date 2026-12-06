# -*- coding: utf-8 -*-
"""第 3 档数据装配：合成 10000（tech-bank 475 + tech2 1670 + tech3 5200 + 通用 2655）+ CS 7000 + 朗读 3000 = 20000。
标签统一走模型原生形态归一化。训练/验证 19400 + 600。
"""
import json, os, random, collections, pathlib, re, importlib.util
ROOT = r'D:\Study\asr-finetune'
DS = r'D:\Study\datasets\aishell'
CSWAV = r'D:\Study\asr-test\cs-dialogue\short_wav'
IDX = r'D:\Study\asr-test\cs-dialogue-index'
random.seed(20261210)
_spec = importlib.util.spec_from_file_location('nl', os.path.join(ROOT, 'tools', 'normalize-label.py'))
_nl = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_nl)
normalize = _nl.normalize

def load(p): return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
W = lambda *a: os.path.join(ROOT, '02-tts', *a)
def wav_existing(id_, extra=()):
    for p in list(extra) + [W('wav-tech3-trim', id_+'.wav'), W('wav-tech3', id_+'.wav'),
              W('wav-tech2-trim', id_+'.wav'), W('wav-tech2', id_+'.wav'), W('wav-v7', id_+'.wav'),
              W('wav-train2','index-tts', id_+'.wav'), W('wav-train','index-tts', id_+'.wav'),
              W('wav-index-fill-trim', id_+'.wav'), W('wav-tech','index-tts', id_+'.wav'), W('wav-tech','gpt-sovits', id_+'.wav')]:
        if os.path.exists(p): return p
    return None

dropped = set(x.replace('syn-','') for x in json.load(open(os.path.join(ROOT,'tmp','sentence-fix-report.json'), encoding='utf-8'))['dropped'])
fixed = {r['sourceLine']: r for r in load(os.path.join(ROOT,'01-sentences','train-fixed.jsonl'))}

synth=[]; miss=[]
for o in load(os.path.join(ROOT,'01-sentences','tech-bank.jsonl')):
    p = wav_existing(o['id'])
    if p: synth.append({'id':o['id'],'wav':p,'text':normalize(o['text_label']),'src':'synth'})
    else: miss.append(o['id'])
for o in load(os.path.join(ROOT,'01-sentences','tech2','tech2-all.jsonl')):
    p = wav_existing(o['id'])
    if p: synth.append({'id':o['id'],'wav':p,'text':normalize(o['text_label']),'src':'synth'})
    else: miss.append(o['id'])
for o in load(os.path.join(ROOT,'01-sentences','tech3','tech3-all.jsonl')):
    p = wav_existing(o['id'])
    if p: synth.append({'id':o['id'],'wav':p,'text':normalize(o['text_label']),'src':'synth'})
    else: miss.append(o['id'])
t2 = load(os.path.join(ROOT,'01-sentences','train2-manifest.jsonl'))
random.shuffle(t2)
gen=[]
for o in t2:
    if o['id'] in dropped: continue
    p = wav_existing(o['id'])
    if not p: continue
    f = fixed.get(o['sourceLine'])
    gen.append({'id':o['id'],'wav':p,'text':normalize(f['text_label'] if f else o['text_label']),'src':'synth'})
    if len(gen) >= 2655: break
synth += gen
print('synth', len(synth), 'missing', len(miss))
assert len(synth) == 10000, 'synth %d' % len(synth)

# 朗读 3000
trans={}
for line in open(os.path.join(DS,'aishell_transcript_v0.8.txt'), encoding='utf-8'):
    parts=line.strip().split(' ',1)
    if len(parts)==2: trans[parts[0]]=parts[1].replace(' ','')
import soundfile as sf
wavs=[os.path.join(r,f) for r,_,fs in os.walk(os.path.join(DS,'wav')) for f in fs if f.endswith('.wav')]
random.shuffle(wavs)
read=[]
for w in wavs:
    k=os.path.splitext(os.path.basename(w))[0]
    if k not in trans: continue
    try: info=sf.info(w)
    except Exception: continue
    if 2.0<=info.duration<=8.0:
        read.append({'id':'read-'+k,'wav':w,'text':normalize(trans[k]),'src':'read'})
    if len(read)>=3000: break
assert len(read)==3000, 'read %d' % len(read)

# CS 7000，按测试集英文浓度分桶
def strip_tags(s):
    out, i = [], 0
    while i < len(s):
        if s[i]=='<':
            j=s.find('>',i)
            if j>i and (j-i)<=8: i=j+1; continue
        out.append(s[i]); i+=1
    return ''.join(out)
def latin(s):
    s2=s.replace(' ','')
    return sum(1 for c in s2 if c.isascii() and c.isalpha())/max(1,len(s2))
def binof(x): return '%d.0' % min(9,int(x*10))
wavmap={p.stem:str(p) for p in pathlib.Path(CSWAV).rglob('*.wav')}
used={x.strip() for x in open(os.path.join(ROOT,'03-cs-dialogue','train-1000','list.txt'),encoding='utf-8') if x.strip()}
test={x.strip() for x in open(os.path.join(ROOT,'05-test','cs-dialogue-test','list.txt'),encoding='utf-8') if x.strip()}
pool=[]
for line in open(os.path.join(IDX,'train_text.txt'),encoding='utf-8'):
    if not line.strip(): continue
    parts=line.strip().split(' ',1)
    if len(parts)<2: continue
    cid,txt=parts
    if cid in used or cid in test or cid not in wavmap: continue
    t=strip_tags(txt)
    if not t: continue
    pool.append({'id':cid,'txt':t,'p':wavmap[cid]})
testp=load(os.path.join(ROOT,'tmp','cs-en-pairs.jsonl'))
tc=collections.Counter(binof(latin(r['text'])) for r in testp)
by=collections.defaultdict(list)
for r in pool: by[binof(latin(r['txt']))].append(r)
for k in by: random.shuffle(by[k])
cs=[]
for k in ['%d.0'%i for i in range(10)]:
    want=round(7000*tc.get(k,0)/len(testp))
    take=by[k][:want]
    if len(take)<want: raise SystemExit('bin %s short %d < %d'%(k,len(take),want))
    cs += [{'id':'cs-'+x['id'],'wav':x['p'],'text':normalize(strip_tags(x['txt'])),'src':'cs'} for x in take]
assert len(cs)==7000, 'cs %d'%len(cs)

rows=synth+read+cs
random.shuffle(rows)
val=[]
for src,n in (('synth',200),('read',200),('cs',200)):
    val += [r for r in rows if r['src']==src][:n]
vids={r['id'] for r in val}
train=[r for r in rows if r['id'] not in vids]
out=os.path.join(ROOT,'04-train-data')
def dump(name,part):
    with open(os.path.join(out,name),'w',encoding='utf-8') as f:
        for r in part: f.write(json.dumps({'id':r['id'],'wav':r['wav'],'text':r['text'],'src':r['src']},ensure_ascii=False)+'\n')
dump('train3.jsonl',train); dump('val3.jsonl',val)
print(json.dumps({'train':len(train),'val':len(val),'src':dict(collections.Counter(r['src'] for r in train))},ensure_ascii=False))
