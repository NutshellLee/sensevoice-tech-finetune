# -*- coding: utf-8 -*-
"""第 2 档数据装配 v8（2026-12-02 用户定：合成 4800 / CS 4200 / 朗读 3000）。
合成 = 通用 2655 + 技术 2145（tech-bank 475 + tech2 新写 1670）。
训练/验证 11400 + 600（三类各 200）。
"""
import json, os, random, collections, pathlib, re, importlib.util
_spec = importlib.util.spec_from_file_location("nl", r"D:\Study\asr-finetune\tools\normalize-label.py")
_nl = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_nl)
normalize = _nl.normalize
ROOT = r'D:\Study\asr-finetune'
DS = r'D:\Study\datasets\aishell'
CSWAV = r'D:\Study\asr-test\cs-dialogue\short_wav'
IDX = r'D:\Study\asr-test\cs-dialogue-index'
random.seed(20261209)

def load(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]

fixed = load(os.path.join(ROOT, '01-sentences', 'train-fixed.jsonl'))
fixed_by_src = {r['sourceLine']: r for r in fixed}
dropped = set(x.replace('syn-', '') for x in json.load(open(os.path.join(ROOT, 'tmp', 'sentence-fix-report.json'), encoding='utf-8'))['dropped'])

W = lambda *a: os.path.join(ROOT, '02-tts', *a)
def wav_existing(id_, extra=()):
    paths = list(extra) + [W('wav-v7', id_ + '.wav'), W('wav-train2', 'index-tts', id_ + '.wav'),
              W('wav-train', 'index-tts', id_ + '.wav'), W('wav-index-fill-trim', id_ + '.wav'),
              W('wav-tech', 'index-tts', id_ + '.wav'), W('wav-tech', 'gpt-sovits', id_ + '.wav'),
              W('wav-tech2-trim', id_ + '.wav'), W('wav-tech2', id_ + '.wav')]
    for p in paths:
        if os.path.exists(p):
            return p
    return None

synth = []; miss = []
tech = load(os.path.join(ROOT, '01-sentences', 'tech-bank.jsonl'))
for o in tech:
    p = wav_existing(o['id'])
    if p: synth.append({'id': o['id'], 'wav': p, 'text': normalize(o['text_label']), 'src': 'synth'})
    else: miss.append(o['id'])
print('tech-bank', len(tech), 'missing', len(miss), miss[:5])

neu = load(os.path.join(ROOT, '01-sentences', 'tech2', 'tech2-all.jsonl'))
for o in neu:
    p = wav_existing(o['id'])
    if p: synth.append({'id': o['id'], 'wav': p, 'text': normalize(o['text_label']), 'src': 'synth'})
    else: miss.append(o['id'])
print('tech2', len(neu), 'missing total', len(miss), miss[:5])

t2 = load(os.path.join(ROOT, '01-sentences', 'train2-manifest.jsonl'))
random.shuffle(t2)
gen = []
for o in t2:
    if o['id'] in dropped: continue
    p = wav_existing(o['id'])
    if not p: continue
    f = fixed_by_src.get(o['sourceLine'])
    text = normalize(f['text_label'] if f else o['text_label'])
    gen.append({'id': o['id'], 'wav': p, 'text': text, 'src': 'synth'})
    if len(gen) >= 2655: break
print('generic picked', len(gen))
synth += gen
assert len(synth) == 4800, 'synth != 4800: %d' % len(synth)

# ---- 朗读 3000 ----
trans = {}
for line in open(os.path.join(DS, 'aishell_transcript_v0.8.txt'), encoding='utf-8'):
    parts = line.strip().split(' ', 1)
    if len(parts) == 2: trans[parts[0]] = parts[1].replace(' ', '')
import soundfile as sf
wavs = []
for root, _, files in os.walk(os.path.join(DS, 'wav')):
    for f in files:
        if f.endswith('.wav'): wavs.append(os.path.join(root, f))
random.shuffle(wavs)
read = []
for w in wavs:
    k = os.path.splitext(os.path.basename(w))[0]
    if k not in trans: continue
    try: info = sf.info(w)
    except Exception: continue
    if 2.0 <= info.duration <= 8.0:
        read.append({'id': 'read-' + k, 'wav': w, 'text': normalize(trans[k]), 'src': 'read'})
    if len(read) >= 3000: break
assert len(read) == 3000, 'read %d' % len(read)

# ---- CS 4200，按测试集拉丁字占比分桶 ----
def strip_tags(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '<':
            j = s.find('>', i)
            if j > i and (j - i) <= 8:
                i = j + 1; continue
        out.append(s[i]); i += 1
    return ''.join(out)
def normalize_label(s):
    t = re.sub(r'[\u3000-\u303f\uff00-\uffef，。？！、；：,.?!;:"\'""\(\)《》<>\[\]\{\}…—\-–/\\|@#$%^&*+=~`]', ' ', s)
    t = re.sub(r'[0-9]', lambda m: '零一二三四五六七八九'[int(m.group())], t)
    return re.sub(r'\s+', ' ', t.lower()).strip()

def latin(s):
    s2 = s.replace(' ', '')
    return sum(1 for c in s2 if c.isascii() and c.isalpha()) / max(1, len(s2))
def binof(x): return '%d.%d' % (min(9, int(x * 10)), 0)
wavmap = {p.stem: str(p) for p in pathlib.Path(CSWAV).rglob('*.wav')}
used = {x.strip() for x in open(os.path.join(ROOT, '03-cs-dialogue', 'train-1000', 'list.txt'), encoding='utf-8') if x.strip()}
test = {x.strip() for x in open(os.path.join(ROOT, '05-test', 'cs-dialogue-test', 'list.txt'), encoding='utf-8') if x.strip()}
pool = []
for line in open(os.path.join(IDX, 'train_text.txt'), encoding='utf-8'):
    if not line.strip(): continue
    parts = line.strip().split(' ', 1)
    if len(parts) < 2: continue
    cid, txt = parts
    if cid in used or cid in test or cid not in wavmap: continue
    t = strip_tags(txt)
    if not t: continue
    pool.append({'id': cid, 'txt': t, 'p': wavmap[cid]})
testp = load(os.path.join(ROOT, 'tmp', 'cs-en-pairs.jsonl'))
tc = collections.Counter(binof(latin(r['text'])) for r in testp)
by_bin = collections.defaultdict(list)
for r in pool: by_bin[binof(latin(r['txt']))].append(r)
for k in by_bin: random.shuffle(by_bin[k])
cs = []
for k in ['%d.0' % i for i in range(10)]:
    want = round(4200 * tc.get(k, 0) / len(testp))
    take = by_bin[k][:want]
    if len(take) < want:
        raise SystemExit('bin %s short %d < %d' % (k, len(take), want))
    cs += [{'id': 'cs-' + x['id'], 'wav': x['p'], 'text': normalize(strip_tags(x['txt'])), 'src': 'cs'} for x in take]
assert len(cs) == 4200, 'cs %d' % len(cs)

rows = synth + read + cs
random.shuffle(rows)
val = []
for src, n in (('synth', 200), ('read', 200), ('cs', 200)):
    part = [r for r in rows if r['src'] == src][:n]
    val += part
vids = set(r['id'] for r in val)
train = [r for r in rows if r['id'] not in vids]
out = os.path.join(ROOT, '04-train-data')
def dump(name, part):
    with open(os.path.join(out, name), 'w', encoding='utf-8') as f:
        for r in part: f.write(json.dumps({'id': r['id'], 'wav': r['wav'], 'text': r['text'], 'src': r['src']}, ensure_ascii=False) + '\n')
dump('train2-v10.jsonl', train); dump('val2-v10.jsonl', val)
def eng(r): return 1 if len([c for c in r['text'] if c.isalpha()]) >= 2 else 0
def stats(part, name):
    print(json.dumps({'part': name, 'n': len(part), 'uniq': len(set(r['id'] for r in part)),
        'src': dict(collections.Counter(r['src'] for r in part)),
        'engPct': round(sum(eng(r) for r in part) / len(part) * 100, 1)}, ensure_ascii=False))
stats(train, 'train'); stats(val, 'val')
print(json.dumps({'csLatinMean': round(sum(latin(r['text']) for r in cs) / len(cs), 3)}, ensure_ascii=False))
