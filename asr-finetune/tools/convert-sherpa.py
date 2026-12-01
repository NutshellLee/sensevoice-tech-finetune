# -*- coding: utf-8 -*-
"""把一个 FunASR 导出的 SenseVoice ONNX 目录转成 sherpa-onnx 可用格式。
用法: python convert-sherpa.py <model_dir> <out_dir>
要求 model_dir 下有 model.onnx 和 tokens.json。
"""
import json, os, sys
import onnx
from onnxruntime.quantization import quantize_dynamic, QuantType

SRC_DIR, DST_DIR = sys.argv[1], sys.argv[2]
SRC = os.path.join(SRC_DIR, "model.onnx")
REF = r"C:\Users\Administrator\.dsh\speech-to-text\sensevoice\models\sensevoice-onnx\model.int8.onnx"
os.makedirs(DST_DIR, exist_ok=True)
m = onnx.load(SRC, load_external_data=False)
g = m.graph
rename = {"speech": "x", "speech_lengths": "x_length", "language": "language", "textnorm": "text_norm", "ctc_logits": "logits"}
for n in g.node:
    for i, name in enumerate(n.input):
        if name in rename: n.input[i] = rename[name]
    for i, name in enumerate(n.output):
        if name in rename: n.output[i] = rename[name]
for i in g.input:
    if i.name in rename: i.name = rename[i.name]
for o in g.output:
    if o.name in rename: o.name = rename[o.name]
keep = [o for o in g.output if o.name == "logits"]
del g.output[:]; g.output.extend(keep)
ref = onnx.load(REF, load_external_data=False)
del m.metadata_props[:]
for p in ref.metadata_props:
    if p.key == "onnx.infer": continue
    e = m.metadata_props.add(); e.key = p.key; e.value = p.value
onnx.checker.check_model(m)
out = os.path.join(DST_DIR, "model.onnx")
onnx.save(m, out)
tokens = json.load(open(os.path.join(SRC_DIR, "tokens.json"), encoding="utf-8"))
with open(os.path.join(DST_DIR, "tokens.txt"), "w", encoding="utf-8") as f:
    for i, t in enumerate(tokens):
        f.write(f"{t} {i}\n")
q = os.path.join(DST_DIR, "model.int8.onnx")
quantize_dynamic(out, q, weight_type=QuantType.QInt8)
print(json.dumps({"onnx": out, "int8": q, "tokens": len(tokens)}))
