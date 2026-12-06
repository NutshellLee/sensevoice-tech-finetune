# -*- coding: utf-8 -*-
import json, os, sys, random, importlib.util
spec=importlib.util.spec_from_file_location('nlabel', r'D:\Study\asr-finetune\tools\normalize-label.py')
nl=importlib.util.module_from_spec(spec); spec.loader.exec_module(nl)
import soundfile as sf
T=r'D:\Study\asr-finetune'
src=os.path.join(T,'tmp','volc-file-voice.jsonl')
rows=[]
for l in open(src,encoding='utf-8'):
    if not l.strip(): continue
    r=json.loads(l)
    if r.get('code')!='20000000' or not r.get('text'): continue
    f=r['file']; p=os.path.join(r'D:\Study\voice-samples',f)
    if not os.path.exists(p): continue
    try: info=sf.info(p); sec=info.frames/info.samplerate
    except Exception: continue
    label=nl.normalize(r['text'])
    cjk=sum(1 for ch in label if '\u4e00'<=ch<='\u9fff')
    if not label or len(label)<2 or sec<0.4: continue
    rows.append({'file':f,'wav':p,'text':r['text'],'label':label,'sec':round(sec,2)})
rows.sort(key=lambda x:x['file'])
random.Random(42).shuffle(rows)
n=len(rows); ntest=max(1,round(n*0.2))
for i,r in enumerate(rows):
    r['split']='test' if i<ntest else 'train'
out=os.path.join(T,'04-train-data','real-voice-labels.jsonl')
with open(out,'w',encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r,ensure_ascii=False)+'\n')
print('n',n,'train',n-ntest,'test',ntest,'out',out)
