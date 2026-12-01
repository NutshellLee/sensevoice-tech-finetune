# -*- coding: utf-8 -*-
"""用 sherpa-onnx SenseVoice int8 跑 CER 基线。
用法: python asr-eval.py <pairs.jsonl> <out.json> [limit]
pairs.jsonl 每行 {"id","wav","text"}；输出总 CER、句数、逐句错误数、耗时。
"""
import sys, json, time, unicodedata
import soundfile as sf
import sherpa_onnx

pairs_path, out_path = sys.argv[1], sys.argv[2]
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 0

MODEL = r"C:\Users\Administrator\.dsh\speech-to-text\sensevoice\models\sensevoice-onnx\model.int8.onnx"
TOKENS = r"C:\Users\Administrator\.dsh\speech-to-text\sensevoice\models\sensevoice-onnx\tokens.txt"

rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
    model=MODEL, tokens=TOKENS, use_itn=False, language="zh", num_threads=4)

def norm(s):
    s = unicodedata.normalize("NFKC", s)
    out = []
    for ch in s.lower():
        if ch.isspace():
            continue
        if unicodedata.category(ch)[0] == "P":
            continue
        out.append(ch)
    return "".join(out)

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

items = [json.loads(l) for l in open(pairs_path, encoding="utf-8") if l.strip()]
if limit:
    items = items[:limit]
t0 = time.time()
tot_err = tot_len = 0
rows = []
for i, it in enumerate(items, 1):
    x, sr = sf.read(it["wav"])
    if x.ndim > 1:
        x = x.mean(1)
    st = rec.create_stream()
    st.accept_waveform(sr, x.astype("float32"))
    rec.decode_stream(st)
    hyp = norm(st.result.text)
    ref = norm(it["text"])
    d = edit_distance(hyp, ref)
    tot_err += d
    tot_len += max(1, len(ref))
    rows.append({"id": it["id"], "ref": ref[:40], "hyp": hyp[:40], "edit": d, "len": len(ref)})
    if i % 500 == 0:
        print(f"progress {i}/{len(items)} cer={tot_err/max(1,tot_len):.4f}", flush=True)

res = {"n": len(items), "cer": round(tot_err / max(1, tot_len), 4),
       "totErr": tot_err, "totLen": tot_len, "elapsedSec": round(time.time() - t0, 1)}
json.dump({"summary": res, "rows": rows}, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
