# -*- coding: utf-8 -*-
"""按计划 3.4：训练标签不加句子标点，但专有名词原拼写保留（3.4 第 4 条例外）。
从 text_tts 重建 text_label，只删句子标点，保留 - 和下划线。
"""
import json, re
P = r'D:\Study\asr-finetune\01-sentences\tech-bank.jsonl'
DROP = '，。！？；：、,.!?;:""\'\'（）()【】[]《》<>…'
rows = [json.loads(l) for l in open(P, encoding='utf-8') if l.strip()]
n = 0
for r in rows:
    lab = ''.join(ch for ch in r['text_tts'] if ch not in DROP and not ch.isspace())
    if lab != r['text_label']:
        r['text_label'] = lab; n += 1
with open(P, 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('fixed', n, 'of', len(rows))
for r in rows:
    if r['term'] == 'sherpa-onnx':
        print('sample', r['id'], r['text_label']); break
