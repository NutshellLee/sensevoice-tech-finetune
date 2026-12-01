# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, r'D:\Study\funasr')
from funasr.datasets.audio_datasets.sensevoice2jsonl import gen_jsonl_from_wav_text_list
ROOT = r'D:\Study\asr-finetune\04-train-data'
L = os.path.join(ROOT, 'list4')
for split in ('train', 'val'):
    b = os.path.join(L, split)
    out = os.path.join(ROOT, split + '_sv4.jsonl')
    gen_jsonl_from_wav_text_list([b+'_wav.scp', b+'_text.txt', b+'_lang.txt', b+'_emo.txt', b+'_event.txt'],
        data_type_list=['source','target','text_language','emo_target','event_target'],
        jsonl_file_out=out, model_dir='iic/SenseVoiceSmall')
    print('wrote', out)
