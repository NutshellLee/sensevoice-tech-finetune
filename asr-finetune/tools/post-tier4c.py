# -*- coding: utf-8 -*-
import json, os, shutil, subprocess, time
ROOT = r'D:\Study\asr-finetune'
RUN = os.path.join(ROOT, '06-runs', 'sensevoice-tier4c')
PY1 = r'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
PY2 = r'D:\Study\projects\index-tts\venv\Scripts\python.exe'
CACHE = r'C:\Users\Administrator\.cache\modelscope\models\iic--SenseVoiceSmall\snapshots\master'
SCAN = os.path.join(ROOT, 'tmp', 'scan-tier4c.json')
SUMMARY = os.path.join(ROOT, 'tmp', 'tier4c-results.json')
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def wait_done(limit_h=6.0):
    t0 = time.time()
    while time.time() - t0 < limit_h * 3600:
        eps = [f for f in os.listdir(RUN) if f.startswith('model.pt.ep') and f.split('.ep')[-1].isdigit()]
        if 'model.pt.ep15' in eps and time.time() - os.path.getmtime(os.path.join(RUN, 'model.pt.ep15')) > 120:
            log('training done'); return True
        time.sleep(60)
    log('wait timeout'); return False
def run(cmd, timeout=5400):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    if p.returncode != 0: log('ERR', ' '.join(cmd)[:160], (p.stderr or '')[-300:])
    return p
def mkstage(tag, src_pt):
    stage = os.path.join(ROOT, '06-runs', '._cand_tier4c' + tag)
    os.makedirs(stage, exist_ok=True)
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
    ok = 'EXPORTED' in (p.stdout or '')
    log('export', os.path.basename(stage), ok)
    return ok
def main():
    if not wait_done(): return
    if not os.path.exists(SCAN):
        run([PY1, os.path.join(ROOT, 'tools', 'epoch-scan.py'), RUN, os.path.join(ROOT, 'tmp', 'scan-pairs.jsonl'), SCAN, '1000'])
    rows = json.load(open(SCAN, encoding='utf-8')); rows.sort(key=lambda r: r['cer'])
    eps = [int(r['ckpt'].split('.ep')[-1]) for r in rows]
    log('scan top', [(r['ckpt'], r['cer']) for r in rows[:4]])
    combos = {'single': [eps[0]], 'avg3': sorted(eps[:3]), 'avg5': sorted(eps[:5]), 'avg10': sorted(eps[:10])}
    summary = {'scan': rows, 'candidates': {}}
    for tag, es in combos.items():
        avgdir = os.path.join(ROOT, '06-runs', '._avg_tier4c' + tag)
        if not os.path.exists(os.path.join(avgdir, 'model.pt')):
            run([PY1, os.path.join(ROOT, 'tools', 'avg-only.py'), RUN, ','.join(map(str, es)), 'tier4c' + tag])
        stage = mkstage(tag, os.path.join(avgdir, 'model.pt'))
        if not os.path.exists(os.path.join(stage, 'model.onnx')) and not export(stage):
            summary['candidates'][tag] = {'error': 'export'}; continue
        dst = os.path.join(ROOT, '06-runs', 'tier4c' + tag + '-sherpa')
        if not os.path.exists(os.path.join(dst, 'model.int8.onnx')):
            run([PY1, os.path.join(ROOT, 'tools', 'convert-sherpa.py'), stage, dst])
        res = {}
        for name, pairs in (('aishell', 'aishell-pairs.jsonl'), ('cs', 'cs-en-pairs.jsonl'), ('scene', 'scene-pairs-fix.jsonl')):
            out = os.path.join(ROOT, 'tmp', 'sherpa-%s-tier4c%s.json' % (name, tag))
            if not os.path.exists(out):
                run([PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(dst, 'model.int8.onnx'), os.path.join(dst, 'tokens.txt'),
                     os.path.join(ROOT, 'tmp', pairs), out, '6', '0', '1'], timeout=5400)
            if os.path.exists(out): res[name] = json.load(open(out, encoding='utf-8'))['summary']['cer']
        out = os.path.join(ROOT, 'tmp', 'sherpa-techtest-tier4c%s.json' % tag)
        if not os.path.exists(out):
            run([PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(dst, 'model.int8.onnx'), os.path.join(dst, 'tokens.txt'),
                 os.path.join(ROOT, 'tmp', 'techtest-cer-pairs.jsonl'), out, '2', '0', '1'], timeout=1800)
        if os.path.exists(out): res['techtest'] = json.load(open(out, encoding='utf-8'))['summary']['cer']
        out = os.path.join(ROOT, 'tmp', 'sherpa-tech3test-tier4c%s.json' % tag)
        if not os.path.exists(out):
            run([PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(dst, 'model.int8.onnx'), os.path.join(dst, 'tokens.txt'),
                 os.path.join(ROOT, 'tmp', 'tier3-test-cer-pairs.jsonl'), out, '4', '0', '1'], timeout=1800)
        if os.path.exists(out): res['tech3test'] = json.load(open(out, encoding='utf-8'))['summary']['cer']
        out = os.path.join(ROOT, 'tmp', 'sherpa-realvoice-tier4c%s.json' % tag)
        if not os.path.exists(out):
            run([PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(dst, 'model.int8.onnx'), os.path.join(dst, 'tokens.txt'),
                 os.path.join(ROOT, 'tmp', 'real-voice-test-pairs.jsonl'), out, '6', '0', '1'], timeout=1800)
        if os.path.exists(out): res['realvoice'] = json.load(open(out, encoding='utf-8'))['summary']['cer']
        summary['candidates'][tag] = {'epochs': es, 'cer': res}
        log('RESULT', tag, res)
        json.dump(summary, open(SUMMARY, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    log('ALL DONE')
main()
