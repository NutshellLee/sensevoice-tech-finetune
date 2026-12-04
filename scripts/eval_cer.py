#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Parallel CER evaluation with sherpa-onnx SenseVoice.

pairs.jsonl: one JSON object per line, { "id": ..., "wav": ..., "text": ... }
Output JSON: { summary: {n, cer, totErr, totLen, elapsedSec}, items: [...] }
"""
import argparse
import json
import os
import re
import time
import unicodedata
from multiprocessing import get_context

TAG = re.compile(r"<|[^|]*|>")


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    return "".join(
        ch.lower() for ch in s
        if not ch.isspace() and unicodedata.category(ch)[0] != "P"
    )


def edit_distance(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def worker(args):
    idx, model, tokens, chunk, threads = args
    import soundfile as sf
    import sherpa_onnx
    rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
        model=model, tokens=tokens, num_threads=threads, use_itn=False, language="zh"
    )
    out = []
    for it in chunk:
        wav = it.get("wav") or it.get("source")
        ref = norm(TAG.sub("", it.get("text") or it.get("ref") or ""))
        try:
            x, sr = sf.read(wav)
            if x.ndim > 1:
                x = x.mean(1)
            st = rec.create_stream()
            st.accept_waveform(sr, x.astype("float32"))
            rec.decode_stream(st)
            hyp = norm(TAG.sub("", st.result.text))
        except Exception:
            hyp = ""
        out.append({
            "id": it.get("id"),
            "ref": ref,
            "hyp": hyp,
            "edit": edit_distance(hyp, ref),
            "len": max(1, len(ref)),
        })
    return idx, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="SenseVoice int8/fp32 onnx")
    ap.add_argument("--tokens", required=True)
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--threads", type=int, default=1, help="sherpa-onnx threads per worker")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    items = [json.loads(l) for l in open(args.pairs, encoding="utf-8-sig") if l.strip()]
    if args.limit:
        items = items[: args.limit]
    n = len(items)
    k = max(1, (n + args.workers - 1) // args.workers)
    chunks = [(i, args.model, args.tokens, items[i:i + k], args.threads) for i in range(0, n, k)]
    t0 = time.time()
    with get_context("spawn").Pool(len(chunks)) as p:
        parts = p.map(worker, chunks)
    rows = [r for _, part in sorted(parts) for r in part]
    err = sum(r["edit"] for r in rows)
    ln = sum(r["len"] for r in rows)
    summary = {
        "n": len(rows),
        "cer": round(err / max(1, ln), 4),
        "totErr": err,
        "totLen": ln,
        "elapsedSec": round(time.time() - t0, 1),
        "workers": len(chunks),
        "threads": args.threads,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "items": rows}, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
