# -*- coding: utf-8 -*-
import json, os, shutil, subprocess, time
ROOT = r'D:\Study\asr-finetune'
RUN = os.path.join(ROOT, '06-runs', 'sensevoice-18')
PY1 = r'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
PY2 = r'D:\Study\projects\index-tts\venv\Scripts\python.exe'
CACHE = r'C:\Users\Administrator\.cache\modelscope\models\iic--SenseVoiceSmall\snapshots\master'
SCAN = os.path.join(ROOT, 'tmp', 'scan-sv18.json')
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
rows = sorted(json.load(open(SCAN, encoding='utf-8')), key=lambda r: r['cer'])
eps = [int(r['ckpt'].split('.ep')[-1]) for r in rows]
combos = {'single': [eps[0]], 'avg3': sorted(eps[:3]), 'avg5': sorted(eps[:5]), 'avg10': sorted(eps[:10])}
def mkstage(tag, src_pt):
    stage = os.path.join(ROOT, '06-runs', '._cand_sv18' + tag); os.makedirs(stage, exist_ok=True)
    cfg = open(os.path.join(RUN, 'config.yaml'), encoding='utf-8').read()
    cfg = '\n'.join(l for l in cfg.splitlines() if not l.strip().startswith(('init_param:', 'output_dir:'))) + '\n'
    open(os.path.join(stage, 'config.yaml'), 'w', encoding='utf-8').write(cfg)
    for f in ('tokens.json', 'chn_jpn_yue_eng_ko_spectok.bpe.model', 'am.mvn'):
        shutil.copy2(os.path.join(CACHE, f), os.path.join(stage, f))
    dst = os.path.join(stage, 'model.pt')
    if os.path.exists(dst): os.remove(dst)
    try: os.link(src_pt, dst)
    except OSError: shutil.copy2(src_pt, dst)
    return stage
def export(stage):
    env = dict(os.environ, STAGE=stage, PYTHONIOENCODING='utf-8')
    code = "import os; from funasr import AutoModel; m=AutoModel(model=os.environ['STAGE'], device='cpu', disable_update=True); print('EXPORTED', m.export(type='onnx', quantize=False))"
    p = subprocess.run([PY1, '-X', 'utf8', '-c', code], capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, timeout=3600)
    ok = 'EXPORTED' in (p.stdout or ''); log('export', stage.split('_')[-1], ok); return ok
for tag, es in combos.items():
    avgdir = os.path.join(ROOT, '06-runs', '._avg_sv18' + tag)
    if not os.path.exists(os.path.join(avgdir, 'model.pt')):
        subprocess.run([PY1, os.path.join(ROOT, 'tools', 'avg-only.py'), RUN, ','.join(map(str, es)), 'sv18' + tag], capture_output=True)
    stage = mkstage(tag, os.path.join(avgdir, 'model.pt'))
    if not os.path.exists(os.path.join(stage, 'model.onnx')): export(stage)
    dst = os.path.join(ROOT, '06-runs', 'sv18' + tag + '-sherpa')
    if not os.path.exists(os.path.join(dst, 'model.int8.onnx')):
        subprocess.run([PY1, os.path.join(ROOT, 'tools', 'convert-sherpa.py'), stage, dst], capture_output=True)
        log('converted', tag)
sets = [('aishell', 'aishell-pairs.jsonl'), ('cs', 'cs-en-pairs.jsonl'), ('scene', 'scene-pairs-fix.jsonl'), ('techtest', 'techtest-cer-pairs.jsonl')]
for name, pairs in sets:
    procs = []
    for tag in combos:
        out = os.path.join(ROOT, 'tmp', 'sherpa-%s-sv18%s.json' % (name, tag))
        if os.path.exists(out): continue
        cmd = [PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(ROOT, '06-runs', 'sv18%s-sherpa' % tag, 'model.int8.onnx'),
               os.path.join(ROOT, '06-runs', 'sv18%s-sherpa' % tag, 'tokens.txt'), os.path.join(ROOT, 'tmp', pairs), out, '1', '0', '1']
        procs.append(subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    for p in procs: p.wait()
    log('set done', name)
summary = {}
for tag in combos:
    d = {}
    for name, _ in sets:
        p = os.path.join(ROOT, 'tmp', 'sherpa-%s-sv18%s.json' % (name, tag))
        if os.path.exists(p): d[name] = json.load(open(p, encoding='utf-8'))['summary']['cer']
    summary[tag] = {'epochs': combos[tag], 'cer': d}
    log('RESULT', tag, d)
json.dump(summary, open(os.path.join(ROOT, 'tmp', 'sv18-results.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
log('ALL DONE')
