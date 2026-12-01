# -*- coding: utf-8 -*-
"""自己拼 SenseVoice 训练 jsonl，不经过 sensevoice2jsonl（规避路径解析问题）。"""
import json, os, re
import soundfile as sf
ROOT = r'D:\Study\asr-finetune'
L = os.path.join(ROOT, '04-train-data', 'list5')
punc = re.compile(r'[，。！？、；：,.!?;:]')

def build(split):
    scp = {}
    for line in open(os.path.join(L, split + '_wav.scp'), encoding='utf-8'):
        if line.strip():
            k, v = line.rstrip('\n').split(' ', 1); scp[k] = v
    text = {}
    for line in open(os.path.join(L, split + '_text.txt'), encoding='utf-8'):
        if line.strip():
            k, v = line.rstrip('\n').split(' ', 1); text[k] = v
    out = os.path.join(ROOT, '04-train-data', split + '_sv5.jsonl')
    n = 0
    with open(out, 'w', encoding='utf-8') as f:
        for k, path in scp.items():
            if k not in text or not os.path.exists(path):
                continue
            try:
                info = sf.info(path)
            except Exception:
                continue
            rows = {'key': k, 'source': path, 'source_len': int(info.frames * 1000 / info.samplerate / 10),
                    'target': text[k], 'target_len': len(text[k]),
                    'with_or_wo_itn': '<|withitn|>' if punc.search(text[k]) else '<|woitn|>',
                    'text_language': '<|zh|>', 'emo_target': '<|NEUTRAL|>', 'event_target': '<|Speech|>'}
            f.write(json.dumps(rows, ensure_ascii=False) + '\n'); n += 1
    print('WROTE', out, n)
build('train'); build('val')
