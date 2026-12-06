# -*- coding: utf-8 -*-
"""第 3 档数据 -> FunASR SenseVoice jsonl（与 build-sv-jsonl5.py 同一逻辑，只换数据源）。
输入 04-train-data/train3.jsonl、val3.jsonl；输出 train_sv_t3.jsonl、val_sv_t3.jsonl。
"""
import json, os, re
import soundfile as sf
ROOT = r'D:\Study\asr-finetune'
punc = re.compile(r'[，。！？、；：,.!?;:]')

def build(src, dst):
    n = 0; miss = 0
    out = os.path.join(ROOT, '04-train-data', dst)
    with open(out, 'w', encoding='utf-8') as f:
        for line in open(os.path.join(ROOT, '04-train-data', src), encoding='utf-8'):
            if not line.strip(): continue
            r = json.loads(line)
            if not os.path.exists(r['wav']):
                miss += 1; continue
            info = sf.info(r['wav'])
            rows = {'key': r['id'], 'source': r['wav'],
                    'source_len': int(info.duration * 100),  # 10ms 帧，按秒算，与加载重采样到 16k 一致
                    'target': r['text'], 'target_len': len(r['text']),
                    'with_or_wo_itn': '<|withitn|>' if punc.search(r['text']) else '<|woitn|>',
                    'text_language': '<|zh|>', 'emo_target': '<|NEUTRAL|>', 'event_target': '<|Speech|>'}
            f.write(json.dumps(rows, ensure_ascii=False) + '\n'); n += 1
    print('WROTE', out, n, 'miss', miss)

build('train3.jsonl', 'train_sv_t3.jsonl'); build('val3.jsonl', 'val_sv_t3.jsonl')