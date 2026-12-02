# -*- coding: utf-8 -*-
"""指定 GPT-SoVITS 版本合成，比较识别回检。用法: python tts-version-test.py <in.jsonl> <outdir> <version>
version: v2 / v4 / v5turbo
"""
import os, sys, json
ROOT = r"D:\Study\projects\GPT-SoVITS"
os.chdir(ROOT); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "GPT_SoVITS"))
import numpy as np, soundfile as sf
from GPT_SoVITS.TTS_infer_pack.TTS import TTS, TTS_Config
IN, OUTDIR, VER = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUTDIR, exist_ok=True)
if VER == 'v2':
    cfg_v = {"version": "v2", "t2s_weights_path": "GPT_SoVITS/pretrained_models/gsv-v2final-pretrained/s1bert25hz-5kh-longer-epoch=12-step=369668.ckpt",
             "vits_weights_path": "GPT_SoVITS/pretrained_models/gsv-v2final-pretrained/s2G2333k.pth"}
elif VER == 'v4':
    cfg_v = {"version": "v4", "t2s_weights_path": "GPT_SoVITS/pretrained_models/s1v3.ckpt",
             "vits_weights_path": "GPT_SoVITS/pretrained_models/gsv-v4-pretrained/s2Gv4.pth",
             "vocoder_weights_path": "GPT_SoVITS/pretrained_models/gsv-v4-pretrained/vocoder.pth"}
else:
    cfg_v = {"version": "v5turbo", "t2s_weights_path": "GPT_SoVITS/pretrained_models/s1v3.ckpt",
             "vits_weights_path": "GPT_SoVITS/pretrained_models/gsv-v5-pretrained/s2Gv5turbo.pth"}
cfg = {"custom": dict({"device": "cuda", "is_half": False,
    "cnhuhbert_base_path": "GPT_SoVITS/pretrained_models/chinese-hubert-base",
    "bert_base_path": "GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large"}, **cfg_v)}
tts = TTS(TTS_Config(cfg))
items = [json.loads(l) for l in open(IN, encoding="utf-8") if l.strip()]
for it in items:
    out = os.path.join(OUTDIR, it["id"] + ".wav")
    if os.path.exists(out) and os.path.getsize(out) > 1000: continue
    inputs = {"text": it["text"], "text_lang": "zh", "ref_audio_path": r"D:\Study\voice-samples\ref-clean.wav",
              "prompt_text": "我我这台机器的显卡是四零七零钛 super 十六 g 显存", "prompt_lang": "zh",
              "top_k": 15, "top_p": 1, "temperature": 1, "text_split_method": "cut5",
              "batch_size": 1, "speed_factor": 1.0, "return_fragment": False, "seed": 42}
    parts = []; sr_out = None
    for sr, audio in tts.run(inputs):
        sr_out = sr; parts.append(audio)
    data = np.concatenate(parts)
    sf.write(out, data, sr_out)
    print("OK", it["id"], flush=True)
