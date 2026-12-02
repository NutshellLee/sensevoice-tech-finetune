# -*- coding: utf-8 -*-
"""诊断实验：只用真实数据（CS + 朗读）建 FunASR jsonl，输出 train_sv7.jsonl / val_sv7.jsonl。"""
import json, os, re
import soundfile as sf
ROOT = 'D:/Study/asr-finetune'
punc = re.compile(r'[，。！？、；：,.!?;:]')
def build(src, dst):
    n = 0; miss = 0
    out = os.path.join(ROOT, '04-train-data', dst)
    with open(out, 'w', encoding='utf-8') as f:
        for line in open(os.path.join(ROOT, '04-train-data', src), encoding='utf-8'):
            if not line.strip(): continue
            r = json.loads(line)
            if r['src'] not in ('cs', 'read'): continue
            if not os.path.exists(r['wav']):
                miss += 1; continue
            info = sf.info(r['wav'])
            rows = {'key': r['id'], 'source': r['wav'],
                    'source_len': int(info.duration * 100),
                    'target': r['text'], 'target_len': len(r['text']),
                    'with_or_wo_itn': '<|withitn|>' if punc.search(r['text']) else '<|woitn|>',
                    'text_language': '<|zh|>', 'emo_target': '<|NEUTRAL|>', 'event_target': '<|Speech|>'}
            f.write(json.dumps(rows, ensure_ascii=False) + '\n'); n += 1
    print('WROTE', out, n, 'miss', miss)
build('train2.jsonl', 'train_sv7.jsonl'); build('val2.jsonl', 'val_sv7.jsonl')