import json, os, glob
import soundfile as sf
import numpy as np
from scipy.signal import resample_poly
OUT = r'D:/Study/asr-finetune/tmp/tts-param-test'
src = os.path.join(OUT, 'ref8s')
dst = os.path.join(OUT, 'ref8s16k')
os.makedirs(dst, exist_ok=True)
for p in glob.glob(os.path.join(src, '*.wav')):
    x, sr = sf.read(p)
    if sr != 16000:
        from math import gcd
        g = gcd(16000, sr)
        x = resample_poly(x, 16000 // g, sr // g)
    sf.write(os.path.join(dst, os.path.basename(p)), x.astype(np.float32), 16000)
meta = json.load(open(os.path.join(OUT, 'meta.json'), encoding='utf-8'))
rows = []
for m in meta:
    rows.append({'id': 'old-' + m['id'], 'wav': m['old_wav'], 'text': m['text']})
    rows.append({'id': 'r16-' + m['id'], 'wav': os.path.join(dst, m['id'] + '.wav'), 'text': m['text']})
with open(os.path.join(OUT, 'pairs-16k.jsonl'), 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('ok')
