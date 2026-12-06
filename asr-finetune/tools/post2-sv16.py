# -*- coding: utf-8 -*-
import json, os, shutil, subprocess, time
ROOT = r'D:\Study\asr-finetune'
RUN = os.path.join(ROOT, '06-runs', 'sensevoice-16')
PY1 = r'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
PY2 = r'D:\Study\projects\index-tts\venv\Scripts\python.exe'
CACHE = r'C:\Users\Administrator\.cache\modelscope\models\iic--SenseVoiceSmall\snapshots\master'
SUMMARY = os.path.join(ROOT, 'tmp', 'sv16-eval-summary2.json')

def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

def mkstage(tag):
    stage = os.path.join(ROOT, '06-runs', '._cand_' + tag)
    os.makedirs(stage, exist_ok=True)
    cfg = open(os.path.join(RUN, 'config.yaml'), encoding='utf-8').read()
    cfg = '\n'.join(l for l in cfg.splitlines() if not l.strip().startswith(('init_param:', 'output_dir:'))) + '\n'
    open(os.path.join(stage, 'config.yaml'), 'w', encoding='utf-8').write(cfg)
    for f in ('tokens.json', 'chn_jpn_yue_eng_ko_spectok.bpe.model', 'am.mvn'):
        shutil.copy2(os.path.join(CACHE, f), os.path.join(stage, f))
    src = os.path.join(ROOT, '06-runs', '._avg_sv16' + tag, 'model.pt')
    dst = os.path.join(stage, 'model.pt')
    if os.path.exists(dst): os.remove(dst)
    try: os.link(src, dst)
    except OSError: shutil.copy2(src, dst)
    return stage

def run(cmd, timeout=3600):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    if p.returncode != 0: log('ERR', cmd[1][:60] if len(cmd)>1 else '', (p.stderr or '')[-300:])
    return p

def export(stage):
    env = dict(os.environ, STAGE=stage, PYTHONIOENCODING='utf-8')
    code = "import os; from funasr import AutoModel; m=AutoModel(model=os.environ['STAGE'], device='cpu', disable_update=True); print('EXPORTED', m.export(type='onnx', quantize=False))"
    p = subprocess.run([PY1, '-X', 'utf8', '-c', code], capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, timeout=3600)
    ok = 'EXPORTED' in (p.stdout or '')
    log('export', os.path.basename(stage), ok)
    return ok

summary = {}
for tag in ['single', 'avg3', 'avg5', 'avg10']:
    t0 = time.time()
    stage = mkstage(tag)
    if not os.path.exists(os.path.join(stage, 'model.onnx')):
        if not export(stage):
            summary[tag] = {'error': 'export failed'}; continue
    dst = os.path.join(ROOT, '06-runs', tag.replace('single','sv16single').replace('avg','sv16avg') + '-sherpa')
    if not os.path.exists(os.path.join(dst, 'model.int8.onnx')):
        run([PY1, os.path.join(ROOT, 'tools', 'convert-sherpa.py'), stage, dst])
    res = {}
    for name, pairs in (('aishell', 'aishell-pairs.jsonl'), ('cs', 'cs-en-pairs.jsonl'), ('scene', 'scene-pairs.jsonl')):
        out = os.path.join(ROOT, 'tmp', 'sherpa-%s-sv16%s.json' % (name, tag))
        if not os.path.exists(out):
            run([PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(dst, 'model.int8.onnx'), os.path.join(dst, 'tokens.txt'),
                 os.path.join(ROOT, 'tmp', pairs), out, '6', '0', '1'], timeout=5400)
        if os.path.exists(out): res[name] = json.load(open(out, encoding='utf-8')).get('cer')
    out = os.path.join(ROOT, 'tmp', 'sherpa-techtest-sv16%s.json' % tag)
    if not os.path.exists(out):
        run([PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(dst, 'model.int8.onnx'), os.path.join(dst, 'tokens.txt'),
             os.path.join(ROOT, 'tmp', 'techtest-cer-pairs.jsonl'), out, '2', '0', '1'], timeout=1800)
    if os.path.exists(out): res['techtest'] = json.load(open(out, encoding='utf-8')).get('cer')
    summary[tag] = res
    log('RESULT', tag, res, 'sec', round(time.time()-t0))
    json.dump(summary, open(SUMMARY, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
log('DONE')
