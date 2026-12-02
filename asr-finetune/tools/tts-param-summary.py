import json, os, collections
OUT = r'D:/Study/asr-finetune/tmp/tts-param-test'
d = json.load(open(os.path.join(OUT, 'cer.json'), encoding='utf-8'))
agg = collections.defaultdict(lambda: [0,0,0,0])
rep = collections.defaultdict(int)
for r in d['rows']:
    arm = r['id'].split('-')[0]
    a = agg[arm]; a[0]+=r['edit']; a[1]+=r['len']; a[2]+=1
    if r['edit'] == 0: a[3]+=1
    if len(r['hyp'])>1 and r['hyp'][0]==r['hyp'][1]: rep[arm]+=1
out = {k: {'cer': round(v[0]/v[1],4), 'n': v[2], 'zero': v[3]} for k,v in agg.items()}
out['hyp首字重复'] = dict(rep)
json.dump(out, open(os.path.join(OUT, 'summary.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
