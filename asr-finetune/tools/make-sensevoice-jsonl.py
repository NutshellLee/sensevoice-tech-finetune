# -*- coding: utf-8 -*-
"""把 04-train-data 的 train/val jsonl 转成 SenseVoice 训练用的 tokenized jsonl。"""
import json, os, sys
sys.path.insert(0, r'D:\Study\funasr')
from funasr.datasets.audio_datasets.sensevoice2jsonl import gen_jsonl_from_wav_text_list

ROOT = r'D:\Study\asr-finetune\04-train-data'
LIST = os.path.join(ROOT, 'list')
os.makedirs(LIST, exist_ok=True)

def build(split):
    rows = [json.loads(l) for l in open(os.path.join(ROOT, split + '.jsonl'), encoding='utf-8') if l.strip()]
    scp = os.path.join(LIST, split + '_wav.scp')
    txt = os.path.join(LIST, split + '_text.txt')
    lang = os.path.join(LIST, split + '_text_language.txt')
    emo = os.path.join(LIST, split + '_emo.txt')
    evt = os.path.join(LIST, split + '_event.txt')
    with open(scp, 'w', encoding='utf-8') as f1, open(txt, 'w', encoding='utf-8') as f2,          open(lang, 'w', encoding='utf-8') as f3, open(emo, 'w', encoding='utf-8') as f4, open(evt, 'w', encoding='utf-8') as f5:
        for r in rows:
            f1.write(f"{r['key']} {r['source']}\n")
            f2.write(f"{r['key']} {r['target']}\n")
            f3.write(f"{r['key']} <|zh|>\n")
            f4.write(f"{r['key']} <|NEUTRAL|>\n")
            f5.write(f"{r['key']} <|Speech|>\n")
    out = os.path.join(ROOT, split + '_sv.jsonl')
    gen_jsonl_from_wav_text_list([scp, txt, lang, emo, evt],
        data_type_list=['source', 'target', 'text_language', 'emo_target', 'event_target'],
        jsonl_file_out=out, model_dir='iic/SenseVoiceSmall')
    print('wrote', out, len(rows))

build('train')
build('val')
