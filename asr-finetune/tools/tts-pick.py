# -*- coding: utf-8 -*-
"""抽 N 条 GPT-SoVITS 幻听的场景句，写 TTS 输入与元数据。用法: python tts-pick.py <N> <seed> <outdir>"""
import json, random, sys, os
N, SEED, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
T = r'D:/Study/asr-finetune'
man = {json.loads(l)['id']: json.loads(l) for l in open(T+'/05-test/scene-1500/manifest.jsonl', encoding='utf-8') if l.strip()}
ps = [json.loads(l) for l in open(T+'/tmp/scene-pairs.jsonl', encoding='utf-8') if l.strip()]
gpt = [x for x in ps if 'gpt-sovits' in x['wav']]
random.seed(SEED)
samp = random.sample(gpt, N)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'tts-in.jsonl'), 'w', encoding='utf-8') as f:
    for x in samp:
        f.write(json.dumps({'id': x['id'], 'text': man[x['id']]['text_tts']}, ensure_ascii=False) + '\n')
json.dump([{'id': x['id'], 'text': man[x['id']]['text_tts'], 'old_wav': x['wav']} for x in samp],
          open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(samp))
