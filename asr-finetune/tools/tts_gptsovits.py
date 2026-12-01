# -*- coding: utf-8 -*-
"""GPT-SoVITS batch TTS. Input JSONL: {"id","text"}; output dir gets <id>.wav + meta jsonl."""
import os, sys, json, time
ROOT = r"D:\Study\projects\GPT-SoVITS"
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "GPT_SoVITS"))
import numpy as np, soundfile as sf
from GPT_SoVITS.TTS_infer_pack.TTS import TTS, TTS_Config

IN = sys.argv[1]
OUTDIR = sys.argv[2]
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else 0
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 42
REF = r"D:\Study\voice-samples\ref-clean.wav"
PROMPT = "我这台我这台机器的显卡是四零七零钛 super 十六 g 显存"
os.makedirs(OUTDIR, exist_ok=True)

cfg = {"custom": {
    "device": "cuda", "is_half": False, "version": "v5turbo",
    "t2s_weights_path": "GPT_SoVITS/pretrained_models/s1v3.ckpt",
    "vits_weights_path": "GPT_SoVITS/pretrained_models/gsv-v5-pretrained/s2Gv5turbo.pth",
    "cnhuhbert_base_path": "GPT_SoVITS/pretrained_models/chinese-hubert-base",
    "bert_base_path": "GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large",
}}
print("LOADING " + time.strftime("%H:%M:%S"), flush=True)
tts = TTS(TTS_Config(cfg))
print("READY", flush=True)

items = [json.loads(l) for l in open(IN, encoding="utf-8") if l.strip()]
if LIMIT:
    items = items[:LIMIT]
meta_path = os.path.join(OUTDIR, "gptsovits-meta.jsonl")
done = set()
if os.path.exists(meta_path):
    for l in open(meta_path, encoding="utf-8"):
        try:
            done.add(json.loads(l)["id"])
        except Exception:
            pass

t0 = time.time()
n_ok = 0
with open(meta_path, "a", encoding="utf-8") as mf:
    for i, it in enumerate(items, 1):
        if it["id"] in done:
            continue
        out = os.path.join(OUTDIR, it["id"] + ".wav")
        try:
            if os.path.exists(out) and os.path.getsize(out) > 1000:
                continue
            inputs = {"text": it["text"], "text_lang": "zh", "ref_audio_path": REF,
                      "prompt_text": PROMPT, "prompt_lang": "zh",
                      "top_k": 15, "top_p": 1, "temperature": 1,
                      "text_split_method": "cut5", "batch_size": 1,
                      "speed_factor": 1.0, "return_fragment": False, "seed": SEED}
            parts = []
            sr_out = None
            for sr, audio in tts.run(inputs):
                sr_out = sr
                parts.append(audio)
            if not parts:
                print(f"ERR {it['id']} empty", flush=True)
                continue
            data = np.concatenate(parts)
            sf.write(out, data, sr_out)
            rec = {"id": it["id"], "file": out, "sr": sr_out,
                   "seconds": round(len(data) / sr_out, 3), "text": it["text"]}
            mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
            mf.flush()
            n_ok += 1
            el = time.time() - t0
            print(f"OK {i}/{len(items)} {it['id']} {rec['seconds']}s elapsed {el:.0f}s", flush=True)
        except Exception as e:
            print(f"ERR {it['id']} {type(e).__name__} {str(e)[:200]}", flush=True)
print(f"DONE ok={n_ok} total={len(items)} elapsed={time.time()-t0:.0f}s", flush=True)
