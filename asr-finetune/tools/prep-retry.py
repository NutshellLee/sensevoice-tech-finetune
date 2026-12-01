# -*- coding: utf-8 -*-
"""按质检报告挑出不合格条目，删掉旧 wav 和 meta 行，生成重试输入。
用法: python prep-retry.py <manifest.jsonl> <report.json> <wav_dir> <meta.jsonl> <out.jsonl>
"""
import sys, json, os
manifest, report, wav_dir, meta_path, out_path = sys.argv[1:6]
rep = json.load(open(report, encoding="utf-8"))
ids = [f["id"] for f in rep.get("failed", [])]
text = {}
for line in open(manifest, encoding="utf-8"):
    if line.strip():
        o = json.loads(line); text[o["id"]] = o.get("text_tts") or o.get("text") or ""
keep = []
removed_meta = 0
if os.path.exists(meta_path):
    for line in open(meta_path, encoding="utf-8"):
        if not line.strip(): continue
        o = json.loads(line)
        if o["id"] in ids: removed_meta += 1
        else: keep.append(line if line.endswith("\n") else line + "\n")
    open(meta_path, "w", encoding="utf-8").writelines(keep)
removed_wav = 0
for fid in ids:
    p = os.path.join(wav_dir, fid + ".wav")
    if os.path.exists(p):
        os.remove(p); removed_wav += 1
rows = [{"id": fid, "text": text.get(fid, "")} for fid in ids if text.get(fid)]
open(out_path, "w", encoding="utf-8").writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
print(json.dumps({"ids": len(ids), "removedWav": removed_wav, "removedMeta": removed_meta, "retryRows": len(rows)}))
