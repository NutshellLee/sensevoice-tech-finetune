# -*- coding: utf-8 -*-
"""CPU 验收：加载导出的 ONNX，跑 20 条，比较输出字数与参考字数的比例。"""
import json, random, re, sys, time, unicodedata
sys.path.insert(0, r'D:\Study\funasr\runtime\python\onnxruntime')
from funasr_onnx import SenseVoiceSmall

MODEL_DIR = r'D:\Study\asr-finetune\06-runs\sensevoice-1'
MANIFEST = r'D:\Study\asr-finetune\02-tts\manifest.jsonl'
TAG = re.compile(r'<\|[^|]*\|>')

def norm(s):
    s = unicodedata.normalize('NFKC', s)
    return ''.join(ch for ch in s if not ch.isspace() and unicodedata.category(ch)[0] != 'P').lower()

rows = [json.loads(l) for l in open(MANIFEST, encoding='utf-8') if l.strip()]
random.seed(7)
picked = random.sample(rows, 20)

t0 = time.time()
m = SenseVoiceSmall(model_dir=MODEL_DIR, batch_size=1, device_id='-1', quantize=False)
print(json.dumps({'load_sec': round(time.time()-t0, 1)}), flush=True)

pass_n = 0
detail = []
for r in picked:
    wav = r['wav'].replace('\\02-tts\\wav\\', '\\02-tts\\wav16k\\')
    t1 = time.time()
    res = m([wav], language='auto', use_itn=False, batch_size=1)
    raw = res[0] if isinstance(res, list) else res
    text = raw['text'] if isinstance(raw, dict) else str(raw)
    text = TAG.sub('', text)
    hyp, ref = norm(text), norm(r['text_label'] or '')
    ratio = len(hyp) / max(1, len(ref))
    ok = 0.5 <= ratio <= 1.5
    pass_n += ok
    detail.append({'id': r['id'], 'ref_len': len(ref), 'hyp_len': len(hyp), 'ratio': round(ratio, 2), 'ok': ok,
                   'hyp': hyp[:40], 'sec': round(time.time()-t1, 2)})
    print(json.dumps({k: detail[-1][k] for k in ('id','ref_len','hyp_len','ratio','ok','sec')}, ensure_ascii=False), flush=True)

out = {'total': len(picked), 'pass': pass_n, 'passRate': round(pass_n/len(picked), 3), 'detail': detail}
json.dump(out, open(r'D:\Study\asr-finetune\tmp\cpu-acceptance.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'pass': pass_n, 'total': len(picked), 'passRate': out['passRate']}))
