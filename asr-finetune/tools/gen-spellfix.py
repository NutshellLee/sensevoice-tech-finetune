
# -*- coding: utf-8 -*-
"""术语读法修正：生成重合成输入。
规则来自 tmp\probe-spell* 的 ASR 回读实验：sovits/vits 必须字母分开才念字母；
funasr 只有 Fun ASR 能念对；aishell 要 A I Shell；vad 用 V A D；onnx 用 O N N X。
标签不动，只改送进 TTS 的文本。"""
import json, os, re
R = r'D:\Study\asr-finetune'
SRC = os.path.join(R, '04-train-data', 'train_sv_t4.jsonl')
OUT = os.path.join(R, 'tmp', 'spellfix-in.jsonl')

RULES = [
    ('gpt sovits', 'gpt S o V I T S'),
    ('gpt-sovits', 'gpt S o V I T S'),
    ('so vits', 'S o V I T S'),
    ('sovits', 'S o V I T S'),
    ('vits', 'V I T S'),
    ('indextts', 'Index TTS'),
    ('funasr', 'Fun ASR'),
    ('aishell', 'A I Shell'),
    ('vad', 'V A D'),
    ('onnx', 'O N N X'),
    ('paraformer', 'pa ra for mar'),
]
synth = {'tech','tech2','tech3','tech3x','tech3g','t4u','t4x'}
rows, out = [], []
seen = set()
for l in open(SRC, encoding='utf-8'):
    if not l.strip(): continue
    r = json.loads(l); pre = r['key'].split('-')[0]
    if pre not in synth: continue
    t = r['target']; tl = t.lower()
    if 'sovits' not in tl and 'vits' not in tl and 'funasr' not in tl and 'aishell' not in tl and 'vad' not in tl and 'onnx' not in tl and 'indextts' not in tl and 'paraformer' not in tl:
        continue
    nt = t
    for a, b in RULES:
        nt = re.sub(a, b, nt, flags=re.I)
    if nt == t: continue
    if r['key'] in seen: continue
    seen.add(r['key'])
    out.append({'id': r['key'], 'text': nt})
    rows.append({'key': r['key'], 'wav': r['source'], 'label': t, 'tts': nt})
with open(OUT, 'w', encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o, ensure_ascii=False) + '\n')
json.dump(rows, open(os.path.join(R,'tmp','spellfix-map.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=0)
print('rows', len(out))
for o in out[:5]: print(o['id'], '|', o['text'])