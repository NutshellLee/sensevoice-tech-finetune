#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Batch synthesis with IndexTTS2 (run inside an index-tts checkout with its venv).

Manifest: { "id": "...", "text": "..." } (text = text_tts, English words written as spoken)
Requires: index-tts repo and checkpoints, a reference wav, and a GPU.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import soundfile as sf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--indextts-root", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--ref", required=True, help="reference wav for the speaker prompt")
    ap.add_argument("--cfg", default="checkpoints/config.yaml")
    ap.add_argument("--model-dir", default="checkpoints")
    ap.add_argument("--lang", default="ZH")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    os.chdir(args.indextts_root)
    sys.path.insert(0, args.indextts_root)
    from indextts.infer_v2_5 import IndexTTS2

    os.makedirs(args.out_dir, exist_ok=True)
    meta_path = os.path.join(args.out_dir, "indextts-meta.jsonl")
    done = set()
    if os.path.exists(meta_path):
        for line in open(meta_path, encoding="utf-8"):
            try:
                done.add(json.loads(line)["id"])
            except Exception:
                pass

    items = [json.loads(l) for l in open(args.manifest, encoding="utf-8") if l.strip()]
    if args.limit:
        items = items[: args.limit]

    print("loading IndexTTS2 ...", flush=True)
    tts = IndexTTS2(cfg_path=args.cfg, model_dir=args.model_dir, use_bf16=True)
    print("ready", flush=True)

    t0 = time.time()
    ok = 0
    with open(meta_path, "a", encoding="utf-8") as mf:
        for i, it in enumerate(items, 1):
            if it["id"] in done:
                continue
            out = os.path.join(args.out_dir, it["id"] + ".wav")
            if os.path.exists(out) and os.path.getsize(out) > 1000:
                continue
            try:
                t1 = time.time()
                tts.infer(spk_audio_prompt=args.ref, text=it["text"], output_path=out,
                          lang=args.lang, verbose=False)
                d, sr = sf.read(out)
                if np.issubdtype(d.dtype, np.integer):
                    d = d.astype(np.float32) / 32768.0
                rec = {"id": it["id"], "file": out, "sr": sr,
                       "seconds": round(len(d) / sr, 3), "text": it["text"],
                       "infer_sec": round(time.time() - t1, 2)}
                mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
                mf.flush()
                ok += 1
                print(f"OK {i}/{len(items)} {it['id']} {rec['seconds']}s", flush=True)
            except Exception as e:
                print(f"ERR {it['id']} {type(e).__name__} {str(e)[:200]}", flush=True)
    print(f"DONE ok={ok} total={len(items)} elapsed={time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
