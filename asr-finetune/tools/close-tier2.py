# -*- coding: utf-8 -*-
import json, os, subprocess, time
ROOT = r'D:\Study\asr-finetune'
PY2 = r'D:\Study\projects\index-tts\venv\Scripts\python.exe'
BASE = r'C:\Users\Administrator\.dsh\speech-to-text\sensevoice\models\sensevoice-onnx'
PAIRS = os.path.join(ROOT, 'tmp', 'scene-pairs-fix.jsonl')
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=3600)
    if p.returncode != 0: log('ERR', (p.stderr or '')[-300:])
    return p
def cer(tag, model_dir):
    out = os.path.join(ROOT, 'tmp', 'sherpa-scene-fix-%s.json' % tag)
    if not os.path.exists(out):
        run([PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(model_dir, 'model.int8.onnx'),
             os.path.join(model_dir, 'tokens.txt'), PAIRS, out, '4', '0', '1'])
    if os.path.exists(out): return json.load(open(out, encoding='utf-8'))['summary']['cer']
    return None
base = cer('baseline', BASE)
log('baseline', base)
res = {'baseline': base}
for tag in ['sv17avg10', 'sv17avg5']:
    m = os.path.join(ROOT, '06-runs', tag + '-sherpa')
    res[tag] = cer(tag, m)
    log(tag, res[tag])
if base:
    res['threshold'] = round(base * 0.7, 4)
res['pass'] = bool(res.get('sv17avg10') is not None and res['threshold'] and res['sv17avg10'] <= res['threshold'])
json.dump(res, open(os.path.join(ROOT, 'tmp', 'tier2-close.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
log('DONE', res)
