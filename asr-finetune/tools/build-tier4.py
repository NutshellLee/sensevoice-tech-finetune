# -*- coding: utf-8 -*-
"""第 4 档总表构建：基表(18822) + 用户用词合成(8000) + 补充句(117) + 真实录音(800)。
输入：
  04-train-data/train_sv_t4_base.jsonl        已去重基表，FunASR 格式，含 tech/cs/read
  02-tts/wav-tier4-user/indextts-meta.jsonl   用户句合成结果
  02-tts/wav-tier4-extra/indextts-meta.jsonl  补充句合成结果
  04-train-data/real-voice-labels.jsonl       真实录音，split=train 进训练
  tmp/tech3-relabel42.json                    42 条错标修正
输出：
  04-train-data/train_sv_t4.jsonl
  tmp/tier4-build-report.json
用法：python build-tier4.py [--write]  不带 --write 只检查不落盘
"""
import json, os, sys, collections, importlib.util
import soundfile as sf

# 复用统一的标签归一化：去标点、数字读成中文、英文小写
_spec = importlib.util.spec_from_file_location('nl', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'normalize-label.py'))
_nl = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_nl)
normalize = _nl.normalize

R = r'D:\Study\asr-finetune'
WRITE = '--write' in sys.argv
def P(*a): return os.path.join(R, *a)

def load_jsonl(p):
    out = []
    for line in open(p, encoding='utf-8'):
        if line.strip(): out.append(json.loads(line))
    return out

def wav_len(p):
    try:
        info = sf.info(p)
        return int(info.duration * 100)
    except Exception:
        return None

def entry(key, source, target, slen):
    return {'key': key, 'source': source, 'source_len': slen,
            'target': target, 'target_len': len(target),
            'with_or_wo_itn': '<|woitn|>', 'text_language': '<|zh|>',
            'emo_target': '<|NEUTRAL|>', 'event_target': '<|Speech|>'}

rep = collections.OrderedDict()
rows = []
seen = set()

# 1) 基表
base = load_jsonl(P('04-train-data', 'train_sv_t4_base.jsonl'))
relabel = {r['id']: r for r in json.load(open(P('tmp', 'tech3-relabel42.json'), encoding='utf-8'))}
# 559 条重合成：音频换了，标签和目标长度都要跟着换
resynth = {}
rp = P('tmp', 'tech3-resynth-in.jsonl')
if os.path.exists(rp):
    for it in load_jsonl(rp):
        resynth[it['id']] = it['text']
missing = []
n_relabel = 0
n_resynth = 0
for r in base:
    changed = False
    if r['key'] in relabel:
        r['target'] = relabel[r['key']]['new']; changed = True; n_relabel += 1
    if r['key'] in resynth:
        r['target'] = normalize(resynth[r['key']]); changed = True; n_resynth += 1
    if changed:
        r['target_len'] = len(r['target'])
        sl = wav_len(r['source'])
        if sl is not None: r['source_len'] = sl
    if not os.path.exists(r['source']):
        missing.append(r['key']); continue
    if r['key'] in seen: continue
    seen.add(r['key']); rows.append(r)
rep['base'] = len(rows)
rep['base_missing_wav'] = len(missing)
rep['relabel_applied'] = n_relabel
rep['resynth_applied'] = n_resynth

# 2) 合成补充
def add_synth(meta_path, prefix, tag):
    if not os.path.exists(meta_path):
        rep[tag] = {'error': 'meta missing'}; return
    n = 0
    for m in load_jsonl(meta_path):
        if not m.get('file') or not os.path.exists(m['file']): continue
        k = m['id']
        if k in seen: continue
        sl = wav_len(m['file'])
        if sl is None: continue
        seen.add(k); rows.append(entry(k, m['file'], normalize(m['text']), sl)); n += 1
    rep[tag] = n

add_synth(P('02-tts', 'wav-tier4-user', 'indextts-meta.jsonl'), 't4u', 'user_synth')
add_synth(P('02-tts', 'wav-tier4-extra', 'indextts-meta.jsonl'), 't4x', 'extra_synth')

# 3) 真实录音 800
rv = load_jsonl(P('04-train-data', 'real-voice-labels.jsonl'))
n_rv = 0; rv_missing = 0
for r in rv:
    if r.get('split') != 'train': continue
    if not os.path.exists(r['wav']): rv_missing += 1; continue
    k = 'real-' + os.path.splitext(os.path.basename(r['wav']))[0]
    if k in seen or not r.get('label'): continue
    sl = wav_len(r['wav'])
    if sl is None: continue
    seen.add(k); rows.append(entry(k, r['wav'], r['label'], sl)); n_rv += 1
rep['real_voice'] = n_rv
rep['real_voice_missing'] = rv_missing

# 4) 审计
kinds = collections.Counter(k.split('-')[0] for k in seen)
rep['total'] = len(rows)
rep['by_prefix'] = dict(kinds)
bad_punct = [r['key'] for r in rows if any(ch in r['target'] for ch in '，。！？、；：,.!?;:')]
bad_upper = [r['key'] for r in rows if any(c.isupper() for c in r['target'])]
rep['target_has_punct'] = len(bad_punct)
rep['target_has_upper'] = len(bad_upper)
dup_key = len(rows) - len({r['key'] for r in rows})
rep['dup_key'] = dup_key

for k, v in rep.items(): print(k, json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v)
if WRITE and rep.get('user_synth', 0) > 0:
    out = P('04-train-data', 'train_sv_t4.jsonl')
    with open(out, 'w', encoding='utf-8') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    json.dump(rep, open(P('tmp', 'tier4-build-report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('WROTE', out, len(rows))
elif WRITE:
    print('SKIP WRITE: user_synth is 0')
