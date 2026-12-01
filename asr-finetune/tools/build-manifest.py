# -*- coding: utf-8 -*-
"""合并两个引擎的合成结果成总清单。
用法: python build-manifest.py <scene_manifest.jsonl> <wav_root> <out.jsonl>
字段: id, engine, wav, sr, seconds, text_tts, text_label, hasEnglish
只收录 wav 存在且 meta 有记录的条目；输出统计。
"""
import sys, json, os

scene_manifest, wav_root, out_path = sys.argv[1:4]
labels = {}
for line in open(scene_manifest, encoding="utf-8"):
    if line.strip():
        o = json.loads(line)
        labels[o["id"]] = o

rows, missing_wav, by_engine = [], 0, {}
for engine, sub in (("gpt-sovits", "gpt-sovits"), ("index-tts", "index-tts")):
    d = os.path.join(wav_root, sub)
    meta = os.path.join(d, "gptsovits-meta.jsonl" if engine == "gpt-sovits" else "indextts-meta.jsonl")
    if not os.path.exists(meta):
        continue
    n = 0
    for line in open(meta, encoding="utf-8"):
        if not line.strip():
            continue
        o = json.loads(line)
        p = o.get("file") or os.path.join(d, o["id"] + ".wav")
        if not os.path.exists(p):
            p = os.path.join(d, o["id"] + ".wav")
        if not os.path.exists(p):
            missing_wav += 1
            continue
        s = labels.get(o["id"], {})
        rows.append({"id": o["id"], "engine": engine, "wav": p, "sr": o.get("sr"),
                     "seconds": o.get("seconds"), "text_tts": o.get("text"),
                     "text_label": s.get("text_label"), "hasEnglish": s.get("hasEnglish")})
        n += 1
    by_engine[engine] = n
rows.sort(key=lambda r: r["id"])
with open(out_path, "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(json.dumps({"rows": len(rows), "byEngine": by_engine, "missingWav": missing_wav}, ensure_ascii=False))
