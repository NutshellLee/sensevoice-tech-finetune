import json, os
OUT = r'D:/Study/asr-finetune/tmp/tts-param-test'
meta = json.load(open(os.path.join(OUT, 'meta.json'), encoding='utf-8'))
rows = []
for m in meta:
    rows.append({'id': 'old-' + m['id'], 'wav': m['old_wav'], 'text': m['text']})
    rows.append({'id': 'sp10-' + m['id'], 'wav': os.path.join(OUT, 'speed1.0', m['id'] + '.wav'), 'text': m['text']})
    rows.append({'id': 'sp085-' + m['id'], 'wav': os.path.join(OUT, 'speed0.85', m['id'] + '.wav'), 'text': m['text']})
with open(os.path.join(OUT, 'pairs.jsonl'), 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('ok', len(rows))
