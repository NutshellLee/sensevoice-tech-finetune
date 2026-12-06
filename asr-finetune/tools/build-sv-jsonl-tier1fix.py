# -*- coding: utf-8 -*-
"""第 1 档重做：沿用 train_sv4/val_sv4 的音频与句子，只把标签按模型原生形态重做。
输出 train_sv1f.jsonl / val_sv1f.jsonl。
"""
import json, os, re, importlib.util
import soundfile as sf
ROOT = r'D:\Study\asr-finetune'
_spec = importlib.util.spec_from_file_location('nl', os.path.join(ROOT, 'tools', 'normalize-label.py'))
_nl = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_nl)
normalize = _nl.normalize
punc = re.compile(r'[，。！？、；：,.!?;:]')
def build(src, dst):
    n = chg = p = u = d = miss = 0
    with open(os.path.join(ROOT, '04-train-data', dst), 'w', encoding='utf-8') as f:
        for line in open(os.path.join(ROOT, '04-train-data', src), encoding='utf-8'):
            if not line.strip(): continue
            r = json.loads(line)
            if not os.path.exists(r['source']):
                miss += 1; continue
            info = sf.info(r['source'])
            old = r['target']; new = normalize(old)
            if new != old: chg += 1
            if punc.search(new): p += 1
            if re.search(r'[A-Z]', new): u += 1
            if re.search(r'[0-9]', new): d += 1
            rows = {'key': r['key'], 'source': r['source'],
                    'source_len': int(info.duration * 100),
                    'target': new, 'target_len': len(new),
                    'with_or_wo_itn': '<|woitn|>' if not punc.search(new) else '<|withitn|>',
                    'text_language': '<|zh|>', 'emo_target': '<|NEUTRAL|>', 'event_target': '<|Speech|>'}
            f.write(json.dumps(rows, ensure_ascii=False) + '\n'); n += 1
    print('WROTE', dst, 'n', n, 'changed', chg, 'punc', p, 'upper', u, 'digit', d, 'miss', miss)
build('train_sv4.jsonl', 'train_sv1f.jsonl')
build('val_sv4.jsonl', 'val_sv1f.jsonl')
