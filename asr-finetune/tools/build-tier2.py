# -*- coding: utf-8 -*-
"""第 2 档训练集装配：合成(两批) + AISHELL 朗读 + CS 真实，合成不超过一半，验证集 300。
用法: python build-tier2.py
"""
import json, os, random
ROOT = r'D:\Study\asr-finetune'
rows = []
seen = set()
# 合成：第一批 + 第二批
for man in ('train-manifest.jsonl', 'train2-manifest.jsonl'):
    p = os.path.join(ROOT, '01-sentences', man)
    if not os.path.exists(p):
        continue
    for line in open(p, encoding='utf-8'):
        if not line.strip():
            continue
        o = json.loads(line)
        batch = 'train' if man == 'train-manifest.jsonl' else 'train2'
        wav = os.path.join(ROOT, '02-tts', 'wav' if batch == 'train' else 'wav-train2',
                           'gpt-sovits' if o['id'].endswith(('1','3','5','7','9')) else 'index-tts', o['id'] + '.wav')
        # 以实际存在的文件为准，两引擎合并后再判断
        cands = [os.path.join(ROOT, '02-tts', base, eng, o['id'] + '.wav')
                 for base in (('wav-train' if batch == 'train' else 'wav-train2'),)
                 for eng in ('gpt-sovits', 'index-tts')]
        real = [c for c in cands if os.path.exists(c)]
        if not real:
            continue
        w = real[0]
        key = ('synth1-' if batch == 'train' else 'synth2-') + o['id']
        if key in seen:
            continue
        seen.add(key)
        rows.append({'id': key, 'wav': w, 'text': o['text_label'], 'src': 'synth'})
# 朗读：AISHELL 池取 2000
read = [json.loads(l) for l in open(os.path.join(ROOT, '03-aishell-read', 'items.jsonl'), encoding='utf-8') if l.strip()]
random.seed(41); random.shuffle(read)
for r in read[:2000]:
    rows.append({'id': 'read-' + r['id'], 'wav': r['wav'], 'text': r['text'], 'src': 'read'})
# CS：从池里按步长取 4140（排除第一批已用）
used = set()
p = os.path.join(ROOT, '03-cs-dialogue', 'train-1000', 'list.txt')
if os.path.exists(p):
    used = {x.strip() for x in open(p, encoding='utf-8') if x.strip()}
pool = [json.loads(l) for l in open(os.path.join(ROOT, '03-cs-dialogue', 'train-4200', 'items.jsonl'), encoding='utf-8') if l.strip()]
pool = [x for x in pool if x['id'] not in used]
random.shuffle(pool)
for x in pool[:4140]:
    rows.append({'id': 'cs-' + x['id'], 'wav': x['p'], 'text': x['txt'], 'src': 'cs'})
syn = [r for r in rows if r['src'] == 'synth']
cs = [r for r in rows if r['src'] == 'cs']
rd = [r for r in rows if r['src'] == 'read']
n = len(rows)
print(json.dumps({'total': n, 'synth': len(syn), 'cs': len(cs), 'read': len(rd),
  'synthPct': round(len(syn)/n*100, 1), 'csPct': round(len(cs)/n*100, 1), 'readPct': round(len(rd)/n*100, 1)}, ensure_ascii=False))
# ---- split and write SenseVoice lists ----
import sys
sys.path.insert(0, r'D:\Study\funasr')
from funasr.datasets.audio_datasets.sensevoice2jsonl import gen_jsonl_from_wav_text_list
random.seed(20261202)
random.shuffle(rows)
val = rows[:600]
train = rows[600:]
L = os.path.join(ROOT, '04-train-data', 'list5')
os.makedirs(L, exist_ok=True)
def write_split(name, part):
    b = os.path.join(L, name)
    with open(b+'_wav.scp','w',encoding='utf-8') as f1, open(b+'_text.txt','w',encoding='utf-8') as f2, \
         open(b+'_lang.txt','w',encoding='utf-8') as f3, open(b+'_emo.txt','w',encoding='utf-8') as f4, \
         open(b+'_event.txt','w',encoding='utf-8') as f5:
        for r in part:
            f1.write(f"{r['id']} {r['wav']}\n"); f2.write(f"{r['id']} {r['text']}\n")
            f3.write(f"{r['id']} <|zh|>\n"); f4.write(f"{r['id']} <|NEUTRAL|>\n"); f5.write(f"{r['id']} <|Speech|>\n")
write_split('train', train); write_split('val', val)
for name in ('train', 'val'):
    b = os.path.join(L, name)
    out = os.path.join(ROOT, '04-train-data', name + '_sv5.jsonl')
    gen_jsonl_from_wav_text_list([b+'_wav.scp', b+'_text.txt', b+'_lang.txt', b+'_emo.txt', b+'_event.txt'],
        data_type_list=['source','target','text_language','emo_target','event_target'],
        jsonl_file_out=out, model_dir='iic/SenseVoiceSmall')
print('WROTE', os.path.join(ROOT,'04-train-data','train_sv5.jsonl'), len(train), len(val))
