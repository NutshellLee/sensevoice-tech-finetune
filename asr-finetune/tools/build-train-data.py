# -*- coding: utf-8 -*-
"""把合成数据和 CS-Dialogue 真实数据合并成 FunASR 训练清单。
用法: python build-train-data.py <synth_manifest.jsonl> <cs_items.jsonl> <out_dir> [val_ratio]
输出 train.jsonl / val.jsonl，字段 key/source/source_len/target/target_len。
"""
import sys, json, os, random
import soundfile as sf

synth_path, cs_path, out_dir = sys.argv[1:4]
val_ratio = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05
os.makedirs(out_dir, exist_ok=True)

rows = []
def add(key, wav, text):
    try:
        info = sf.info(wav)
        source_len = int(info.frames * 1000 / info.samplerate / 10)
    except Exception:
        return 0
    rows.append({"key": key, "source": wav, "source_len": source_len,
                 "target": text, "target_len": len(text)})
    return 1

n1 = 0
for line in open(synth_path, encoding="utf-8"):
    if not line.strip():
        continue
    o = json.loads(line)
    n1 += add(o["id"], o["wav"], o["text_label"])

n2 = 0
for line in open(cs_path, encoding="utf-8"):
    if not line.strip():
        continue
    o = json.loads(line)
    n2 += add(o["id"], o["wav"], o["text"])

random.seed(20261201)
random.shuffle(rows)
n_val = max(1, int(len(rows) * val_ratio))
val, train = rows[:n_val], rows[n_val:]
for name, part in (("train.jsonl", train), ("val.jsonl", val)):
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
        for r in part:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(json.dumps({"synth": n1, "cs": n2, "train": len(train), "val": len(val), "out": out_dir}, ensure_ascii=False))
