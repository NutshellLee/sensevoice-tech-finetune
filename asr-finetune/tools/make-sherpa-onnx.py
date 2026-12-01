# -*- coding: utf-8 -*-
"""把 FunASR 导出的 SenseVoice ONNX 改造成 sherpa-onnx 认的格式。
输入改名 speech->x, speech_lengths->x_length, language->language, textnorm->text_norm；
输出只留 ctc_logits 并改名 logits；补 metadata；写 tokens.txt；再量化 int8。
"""
import json, os, shutil
import onnx
from onnx import TensorProto

SRC_DIR = r"D:\Study\asr-finetune\06-runs\sensevoice-1"
SRC = os.path.join(SRC_DIR, "model.onnx")
DST_DIR = r"D:\Study\asr-finetune\06-runs\sensevoice-1-sherpa"
REF = r"C:\Users\Administrator\.dsh\speech-to-text\sensevoice\models\sensevoice-onnx\model.int8.onnx"
os.makedirs(DST_DIR, exist_ok=True)

m = onnx.load(SRC, load_external_data=False)
g = m.graph

rename = {"speech": "x", "speech_lengths": "x_length", "language": "language", "textnorm": "text_norm",
          "ctc_logits": "logits"}
def apply(nodes):
    for n in nodes:
        for i, name in enumerate(n.input):
            if name in rename: n.input[i] = rename[name]
        for i, name in enumerate(n.output):
            if name in rename: n.output[i] = rename[name]
apply(g.node)
for i in g.input:
    if i.name in rename: i.name = rename[i.name]
for o in g.output:
    if o.name in rename: o.name = rename[o.name]
# 只留 logits 一个输出
keep = [o for o in g.output if o.name == "logits"]
del g.output[:]
g.output.extend(keep)
# 检查有没有悬空引用
names = set()
for n in g.node:
    names.update(n.input); names.update(n.output)
missing = [i.name for i in g.input if i.name not in names and i.name != ""]
print("unused inputs:", missing)

ref = onnx.load(REF, load_external_data=False)
props = {p.key: p.value for p in ref.metadata_props if p.key != "onnx.infer"}
del m.metadata_props[:]
for k, v in props.items():
    m.metadata_props.add().CopyFrom(onnx.StringStringEntryProto(key=k, value=v))
print("metadata keys:", list(props.keys()))

onnx.checker.check_model(m)
out = os.path.join(DST_DIR, "model.onnx")
onnx.save(m, out)
print("saved", out, os.path.getsize(out))

# tokens.txt：sherpa 读的是每行一个 token 的纯文本
tokens = json.load(open(os.path.join(SRC_DIR, "tokens.json"), encoding="utf-8"))
with open(os.path.join(DST_DIR, "tokens.txt"), "w", encoding="utf-8") as f:
    for t in tokens:
        f.write(t + "\n")
print("tokens", len(tokens))

from onnxruntime.quantization import quantize_dynamic, QuantType
q = os.path.join(DST_DIR, "model.int8.onnx")
quantize_dynamic(out, q, weight_type=QuantType.QInt8)
print("quantized", q, os.path.getsize(q))
