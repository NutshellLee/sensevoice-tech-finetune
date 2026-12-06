# -*- coding: utf-8 -*-
"""sensevoice-16 训练结束后：扫权重、选候选、转 sherpa、三套全量 + 技术词测试集。"""
import json, os, subprocess, sys, time, glob

ROOT = r'D:\Study\asr-finetune'
RUN = os.path.join(ROOT, '06-runs', 'sensevoice-16')
PY1 = r'D:\Study\projects\GPT-SoVITS\venv\Scripts\python.exe'
PY2 = r'D:\Study\projects\index-tts\venv\Scripts\python.exe'
SCAN_PAIRS = os.path.join(ROOT, 'tmp', 'scan-pairs.jsonl')
SCAN_OUT = os.path.join(ROOT, 'tmp', 'scan-sv16.json')

def log(*a):
    print(*a, flush=True)

def wait_done():
    while True:
        eps = [int(f.split('.ep')[-1]) for f in os.listdir(RUN) if f.startswith('model.pt.ep') and f.split('.ep')[-1].isdigit()]
        if eps and max(eps) >= 15:
            m = max(os.path.getmtime(os.path.join(RUN, 'model.pt.ep15')), 0)
            if time.time() - m > 180:
                log('training done, epochs', sorted(eps)); return
        time.sleep(60)

def run(cmd, timeout=5400):
    log('RUN', ' '.join(cmd)[:300])
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    if p.returncode != 0:
        log('ERR rc', p.returncode, (p.stderr or '')[-800:])
    return p

def main():
    wait_done()
    # 1. 扫权重
    if not os.path.exists(SCAN_OUT):
        run([PY1, os.path.join(ROOT, 'tools', 'epoch-scan.py'), RUN, SCAN_PAIRS, SCAN_OUT, '1000'])
    rows = json.load(open(SCAN_OUT, encoding='utf-8'))
    rows = sorted(rows, key=lambda r: r['cer'])
    log('scan top', [(r['ckpt'], r['cer']) for r in rows[:5]])
    eps = [int(r['ckpt'].split('.ep')[-1]) for r in rows]
    combos = {
        'single': [eps[0]],
        'avg3': sorted(eps[:3]),
        'avg5': sorted(eps[:5]),
        'avg10': sorted(eps[:10]),
    }
    summary = {'scan': rows, 'candidates': {}}
    for tag, es in combos.items():
        stag = '_avg_sv16' + tag
        stage = os.path.join(ROOT, '06-runs', stag)
        if not os.path.exists(os.path.join(stage, 'model.pt')):
            run([PY1, os.path.join(ROOT, 'tools', 'avg-only.py'), RUN, ','.join(map(str, es)), 'sv16' + tag])
        ps = ['powershell', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(ROOT, 'tools', 'eval-candidate2.ps1'), stage, 'sv16' + tag, '6']
        run(ps)
        dst = os.path.join(ROOT, '06-runs', 'sv16' + tag + '-sherpa')
        tech = {}
        for name, pairs in (('aishell', 'aishell-pairs.jsonl'), ('cs', 'cs-en-pairs.jsonl'), ('scene', 'scene-pairs.jsonl')):
            p = os.path.join(ROOT, 'tmp', 'sherpa-%s-sv16%s.json' % (name, tag))
            if os.path.exists(p):
                tech[name] = json.load(open(p, encoding='utf-8')).get('cer')
        out = os.path.join(ROOT, 'tmp', 'sherpa-techtest-sv16%s.json' % tag)
        run([PY2, os.path.join(ROOT, 'tools', 'cer-parallel2.py'), os.path.join(dst, 'model.int8.onnx'),
             os.path.join(dst, 'tokens.txt'), os.path.join(ROOT, 'tmp', 'techtest-cer-pairs.jsonl'), out, '2', '0', '1'], timeout=1800)
        if os.path.exists(out):
            tech['techtest'] = json.load(open(out, encoding='utf-8')).get('cer')
        summary['candidates'][tag] = {'epochs': es, 'cer': tech}
        log(tag, tech)
        json.dump(summary, open(os.path.join(ROOT, 'tmp', 'sv16-eval-summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    log('ALL DONE')

main()
