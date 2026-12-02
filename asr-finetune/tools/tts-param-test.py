# -*- coding: utf-8 -*-
"""同一批句子用不同 TTS 参数合成，比较识别回检难度。
用法: python tts-param-test.py <in.jsonl> <outdir> <speed> <temperature>
"""
import os, sys, json
ROOT = r"D:\Study\projects\GPT-SoVITS"
os.chdir(ROOT); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "GPT_SoVITS"))
import numpy as np, soundfile as sf
from GPT_SoVITS.TTS_infer_pack.TTS import TTS, TTS_Config
IN, OUTDIR, SPEED, TEMP = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
os.makedirs(OUTDIR, exist_ok=True)
cfg = {"custom": {"device": "cuda", "is_half": False, "version": "v5turbo",
    "t2s_weights_path": "GPT_SoVITS/pretrained_models/s1v3.ckpt",
    "vits_weights_path": "GPT_SoVITS/pretrained_models/gsv-v5-pretrained/s2Gv5turbo.pth",
    "cnhuhbert_base_path": "GPT_SoVITS/pretrained_models/chinese-hubert-base",
    "bert_base_path": "GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large"}}
tts = TTS(TTS_Config(cfg))
items = [json.loads(l) for l in open(IN, encoding="utf-8") if l.strip()]
for it in items:
    out = os.path.join(OUTDIR, it["id"] + ".wav")
    if os.path.exists(out) and os.path.getsize(out) > 1000: continue
    inputs = {"text": it["text"], "text_lang": "zh", "ref_audio_path": r"D:\Study\voice-samples\ref-clean.wav",
              "prompt_text": "我我这台机器的显卡是四零七零钛 super 十六 g 显存", "prompt_lang": "zh",
              "top_k": 15, "top_p": 1, "temperature": TEMP, "text_split_method": "cut5",
              "batch_size": 1, "speed_factor": SPEED, "return_fragment": False, "seed": 42}
    parts = []; sr_out = None
    for sr, audio in tts.run(inputs):
        sr_out = sr; parts.append(audio)
    data = np.concatenate(parts)
    sf.write(out, data, sr_out)
    print("OK", it["id"], flush=True)
