#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build FunASR-style train/val manifests from a text manifest and a wav directory.

Manifest: one JSON per line, { "id": "...", "text": "..." }
Audio: <audio-dir>/<id><ext>
"""
import argparse
import json
import os
import random
import wave


def frames(path):
    with wave.open(path, "rb") as w:
        return w.getnframes()


def lang_tag(text):
    has_cjk = any("\u4e00" <= ch <= "\u9fff" for ch in text)
    has_latin = any(ch.isascii() and ch.isalpha() for ch in text)
    if has_cjk and has_latin:
        return "<|zh|>"
    if has_latin and not has_cjk:
        return "<|en|>"
    return "<|zh|>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--audio-dir", required=True)
    ap.add_argument("--audio-ext", default=".wav")
    ap.add_argument("--out-train", required=True)
    ap.add_argument("--out-val", required=True)
    ap.add_argument("--val-count", type=int, default=0)
    ap.add_argument("--val-ratio", type=float, default=0.03)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--keep-duplicates", action="store_true")
    args = ap.parse_args()

    rows = []
    seen = set()
    missing = 0
    dup = 0
    for line in open(args.manifest, encoding="utf-8-sig"):
        if not line.strip():
            continue
        it = json.loads(line)
        text = (it.get("text") or it.get("target") or "").strip()
        if not text:
            continue
        wav = os.path.join(args.audio_dir, str(it["id"]) + args.audio_ext)
        if not os.path.exists(wav):
            missing += 1
            continue
        if not args.keep_duplicates and text in seen:
            dup += 1
            continue
        seen.add(text)
        rows.append({
            "key": it["id"],
            "source": os.path.abspath(wav),
            "source_len": frames(wav),
            "target": text,
            "target_len": len(text),
            "with_or_wo_itn": "<|woitn|>",
            "text_language": lang_tag(text),
            "emo_target": "<|NEUTRAL|>",
            "event_target": "<|Speech|>",
        })

    random.Random(args.seed).shuffle(rows)
    val_n = args.val_count or int(len(rows) * args.val_ratio)
    val = rows[:val_n]
    train = rows[val_n:]
    for path, data in ((args.out_train, train), (args.out_val, val)):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for r in data:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"train": len(train), "val": len(val), "missing": missing, "dup": dup}, ensure_ascii=False))


if __name__ == "__main__":
    main()
