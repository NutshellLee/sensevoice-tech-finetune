# -*- coding: utf-8 -*-
"""indexTTS batch TTS (IndexTTS2). Input JSONL: {"id","text"}; output dir gets <id>.wav + meta jsonl."""
import os, sys, json, time
ROOT = r"D:\Study\projects\index-tts"
os.chdir(ROOT)
sys.path.insert(0, ROOT)
import numpy as np
import soundfile as sf
from indextts.infer_v2_5 import IndexTTS2

IN = sys.argv[1]
OUTDIR = sys.argv[2]
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else 0
REF = r"D:\Study\voice-samples\ref-clean.wav"
os.makedirs(OUTDIR, exist_ok=True)

print("LOADING " + time.strftime("%H:%M:%S"), flush=True)
tts = IndexTTS2(cfg_path="checkpoints/config.yaml", model_dir="checkpoints", use_bf16=True)
print("READY", flush=True)

items = [json.loads(l) for l in open(IN, encoding="utf-8") if l.strip()]
if LIMIT:
    items = items[:LIMIT]
meta_path = os.path.join(OUTDIR, "indextts-meta.jsonl")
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
            t1 = time.time()
            tts.infer(spk_audio_prompt=REF, text=it["text"], output_path=out, lang="ZH", verbose=False)
            d, sr = sf.read(out)
            if np.issubdtype(d.dtype, np.integer):
                d = d.astype(np.float32) / 32768.0
            sec = round(len(d) / sr, 3)
            rec = {"id": it["id"], "file": out, "sr": sr, "seconds": sec,
                   "text": it["text"], "infer_sec": round(time.time() - t1, 2)}
            mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
            mf.flush()
            n_ok += 1
            print(f"OK {i}/{len(items)} {it['id']} {sec}s elapsed {time.time()-t0:.0f}s", flush=True)
        except Exception as e:
            print(f"ERR {it['id']} {type(e).__name__} {str(e)[:200]}", flush=True)
print(f"DONE ok={n_ok} total={len(items)} elapsed={time.time()-t0:.0f}s", flush=True)
