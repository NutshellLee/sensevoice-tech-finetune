import json, os, collections
d = json.load(open(r'D:/Study/asr-finetune/tmp/trim-test/cer.json', encoding='utf-8'))
agg = collections.defaultdict(lambda: [0,0,0])
for r in d['rows']:
    arm = r['id'].split('-')[0]
    a = agg[arm]; a[0]+=r['edit']; a[1]+=r['len']; a[2]+=1
out = {k: {'cer': round(v[0]/v[1],4), 'n': v[2]} for k,v in agg.items()}
json.dump(out, open(r'D:/Study/asr-finetune/tmp/trim-test/summary.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
