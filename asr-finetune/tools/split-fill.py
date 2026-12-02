# -*- coding: utf-8 -*-
"""把尚未合成的补合成清单拆两半，第二半给并行进程用。"""
import json, os
T = 'D:/Study/asr-finetune'
src = os.path.join(T, '02-tts/index-fill-in.jsonl')
dst_dir = os.path.join(T, '02-tts/wav-index-fill')
rows = [json.loads(l) for l in open(src, encoding='utf-8') if l.strip()]
remain = [r for r in rows if not os.path.exists(os.path.join(dst_dir, r['id'] + '.wav'))]
half = remain[1::2]
with open(os.path.join(T, '02-tts/index-fill-in2.jsonl'), 'w', encoding='utf-8') as f:
    for r in half: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('remaining', len(remain), 'second', len(half))
