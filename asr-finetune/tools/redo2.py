# -*- coding: utf-8 -*-
"""6119 条英文脏行重做：同参考音色，中文段 ZH、英文词 EN，拼接输出。"""
import os, sys, re, json, time
import numpy as np, soundfile as sf

# 多实例互斥：合成也串行，避免两个接力实例同时写同一目录
import time as _time, atexit as _atexit
_LOCK = r'D:\Study\asr-finetune\tmp\.work.lock'
def _acquire():
    for _ in range(14400):
        try:
            _fd = os.open(_LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(_fd, str(os.getpid()).encode()); os.close(_fd); return
        except FileExistsError:
            try:
                if _time.time() - os.path.getmtime(_LOCK) > 3 * 3600:
                    os.remove(_LOCK); continue
            except OSError:
                pass
            _time.sleep(1)
    raise SystemExit('lock timeout')
def _release():
    try:
        if os.path.exists(_LOCK): os.remove(_LOCK)
    except OSError:
        pass
_acquire(); _atexit.register(_release)

ROOT = r'D:\Study\projects\index-tts'
os.chdir(ROOT); sys.path.insert(0, ROOT)
from indextts.infer_v2_5 import IndexTTS2
R = r'D:\Study\asr-finetune'
MAP = sys.argv[1] if len(sys.argv)>1 else os.path.join(R,'tmp','redo-map.json')
OUT = sys.argv[2] if len(sys.argv)>2 else os.path.join(R,'02-tts','wav-redo2')
CACHE = os.path.join(R,'tmp','en-cache')
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
print('MAP',MAP,'OUT',OUT,flush=True)
REF = r'D:\Study\voice-samples\ref-clean.wav'
import re as _re
_tok=_re.compile(r'[A-Za-z][A-Za-z0-9._+#-]*')
_all=json.load(open(MAP,encoding='utf-8'))
_seen=[]
for _r in _all:
    for _t in _tok.findall(_r.get('tts') or _r['label']):
        if _t not in _seen: _seen.append(_t)
meta=_seen
print('tokens_for_this_map',len(meta),flush=True)
print('en tokens', len(meta), flush=True)
tts = IndexTTS2(cfg_path='checkpoints/config.yaml', model_dir='checkpoints', use_bf16=True)
print('model ready', flush=True)
tok = re.compile(r'([A-Za-z][A-Za-z0-9._+#-]*)')
def split_seg(t):
    segs=[]; last=0
    for m in tok.finditer(t):
        pre=t[last:m.start()]
        if pre.strip(): segs.append((pre,'ZH'))
        segs.append((m.group(1),'EN'))
        last=m.end()
    tail=t[last:]
    if tail.strip(): segs.append((tail,'ZH'))
    return segs
def slug(t):
    return re.sub(r'[^A-Za-z0-9]','_',t)
# 1) 预生成英文缓存
for t in meta:
    p=os.path.join(CACHE, slug(t)+'.wav')
    if os.path.exists(p) and os.path.getsize(p)>800: continue
    try:
        tts.infer(spk_audio_prompt=REF, text=t, output_path=p, lang='EN', verbose=False)
    except Exception as e:
        print('ERR en',t,type(e).__name__,flush=True)
print('en cache done', flush=True)
# 2) 逐行拼接
rows=json.load(open(MAP, encoding='utf-8'))
done=0; t0=time.time()
for r in rows:
    k=r['key']; outp=os.path.join(OUT,k+'.wav')
    if os.path.exists(outp) and os.path.getsize(outp)>1000: done+=1; continue
    text=r.get('tts') or r['label']
    segs=split_seg(text)
    arrs=[]
    for i,(seg,lang) in enumerate(segs):
        try:
            if lang=='EN':
                ep=os.path.join(CACHE, slug(seg)+'.wav')
                if os.path.exists(ep):
                    a,sr=sf.read(ep,dtype='float32'); arrs.append(a); continue
            tmp=os.path.join(R,'tmp','seg-tmp.wav')
            tts.infer(spk_audio_prompt=REF, text=seg, output_path=tmp, lang=lang, verbose=False)
            a,sr=sf.read(tmp,dtype='float32'); arrs.append(a)
        except Exception as e:
            print('ERR row',k,i,type(e).__name__,str(e)[:80],flush=True)
    if not arrs: continue
    out=np.concatenate(arrs)
    sf.write(outp,out,22050)
    done+=1
    if done % 50 == 0:
        el=time.time()-t0
        print('%d/%d %.0fs' % (done,len(rows),el), flush=True)
print('ALL DONE', flush=True)