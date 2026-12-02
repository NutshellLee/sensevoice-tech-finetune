# -*- coding: utf-8 -*-
"""抽 100 条补合成音频做识别回检。"""
import json, os, random, sys
T = 'D:/Study/asr-finetune'
rows = [json.loads(l) for l in open(os.path.join(T, '02-tts/index-fill-in.jsonl'), encoding='utf-8') if l.strip()]
dir_ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(T, '02-tts/wav-index-fill')
rows = [r for r in rows if os.path.exists(os.path.join(dir_, r['id'] + '.wav'))]
random.seed(9)
samp = random.sample(rows, min(100, len(rows)))
with open(os.path.join(T, 'tmp/fill-sample-pairs.jsonl'), 'w', encoding='utf-8') as f:
    for r in samp:
        f.write(json.dumps({'id': r['id'], 'wav': os.path.join(dir_, r['id'] + '.wav'), 'text': r['text']}, ensure_ascii=False) + '\n')
print('sample', len(samp))