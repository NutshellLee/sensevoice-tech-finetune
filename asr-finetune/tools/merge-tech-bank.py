# -*- coding: utf-8 -*-
import json, os
ROOT = r'D:\Study\asr-finetune'
bank = {}
# 基础 160 条来自 make-tech-bank 的词表（重新构造）
import importlib.util
spec = importlib.util.spec_from_file_location('mtb', os.path.join(ROOT, 'tools', 'make-tech-bank.py'))
mtb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mtb)
for term, sents in mtb.BANK.items():
    bank.setdefault(term, []).extend(sents)
for more in ('tech-bank-more1.json', 'tech-bank-more2.json', 'tech-bank-more3.json'):
    d = json.load(open(os.path.join(ROOT, 'tmp', more), encoding='utf-8'))
    for term, sents in d.items():
        bank.setdefault(term, []).extend(sents)
rows = []
seen = set()
i = 0
for term, sents in bank.items():
    uniq = []
    for s in sents:
        if s in seen: continue
        seen.add(s); uniq.append(s)
    for s in uniq[:60]:
        i += 1
        rows.append({'id': f'tech-{i:04d}', 'term': term, 'text_tts': s, 'text_label': s})
with open(os.path.join(ROOT, '01-sentences', 'tech-bank.jsonl'), 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
# 切两半给两个引擎
os.makedirs(os.path.join(ROOT, '02-tts', 'split-tech'), exist_ok=True)
gpt = [r for idx, r in enumerate(rows) if idx % 2 == 0]
idx = [r for idx, r in enumerate(rows) if idx % 2 == 1]
for name, part in (('gpt.jsonl', gpt), ('index.jsonl', idx)):
    with open(os.path.join(ROOT, '02-tts', 'split-tech', name), 'w', encoding='utf-8') as f:
        for r in part: f.write(json.dumps({'id': r['id'], 'text': r['text_tts']}, ensure_ascii=False) + '\n')
print(json.dumps({'total': len(rows), 'perTerm': {t: sum(1 for r in rows if r['term'] == t) for t in bank}}, ensure_ascii=False))
