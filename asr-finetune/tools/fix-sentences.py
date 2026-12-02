# -*- coding: utf-8 -*-
"""按已确认的错处修正合成句文本，不能定原词的整句删除；输出修正后的句库与删除清单。"""
import json, os
T = 'D:/Study/asr-finetune'
FIX = {
 'syn-train-1147': [('鲁班性','鲁棒性')],
 'syn-train-3838': [('onx','onnx'),('tenscentrt','tensorrt')],
 'syn-train-0434': [('실제','实际')],
 'syn-train-3846': [('cownc','clone')],
 'syn-train-0532': [('流逝','流式')],
 'syn-train-1071': [('流逝','流式')],
 'syn-train-1036': [('onx','onnx')],
 'syn-train-2612': [('军热版','均热板')],
 'syn-train-3026': [('乌邦图','Ubuntu')],
 'syn-train-2448': [('无邦图','Ubuntu')],
 'syn-train-1719': [('raag','RAG')],
 'syn-train-1687': [('raag','RAG')],
 'syn-train-1187': [('中银混合','中英混合')],
 'syn-train-2523': [('九张之光','九章之光')],
 'syn-train-0797': [('金蝉铲','金铲铲')],
 'syn-train-0982': [('spa onx','sherpa-onnx'),('s 跑 onx','sherpa-onnx')],
 'syn-train-0873': [('堆史山','堆屎山')],
 'syn-train-1299': [('技术器','计时器')],
 'syn-train-0733': [('transduor','transducer')],
 'syn-train-1141': [('こう','')],
 'syn-train-2619': [('明轩电竞之行','铭瑄电竞之心')],
 'syn-train-3764': [('gorke','Grok'),('阁洛克伯特','GrokBot'),('郭克博特','GrokBot')],
 'syn-train-3765': [('gorke','Grok'),('阁洛克伯特','Grok')],
 'syn-train-3378': [('防扇','风扇')],
 'syn-train-1829': [('铜场','大厂'),('大场','大厂')],
}
DROP = {'syn-train-'+x for x in ('1509','0634','1498','0830','2530','2938','3369','3861')}
out = []
changed = []
for man in ('train2-manifest.jsonl','train-manifest.jsonl'):
    p = os.path.join(T,'01-sentences',man)
    for l in open(p, encoding='utf-8'):
        if not l.strip(): continue
        o = json.loads(l)
        sid = 'syn-' + o['id']
        if sid in DROP: continue
        new = dict(o)
        lab = o.get('text_label') or ''
        tts = o.get('text_tts') or lab
        for a,b in FIX.get(sid, []):
            lab = lab.replace(a,b); tts = tts.replace(a,b)
        new['text_label'] = lab; new['text_tts'] = tts
        if (lab,tts) != (o.get('text_label'),o.get('text_tts')): changed.append(sid)
        out.append(new)
with open(os.path.join(T,'01-sentences','train-fixed.jsonl'),'w',encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o, ensure_ascii=False)+'\n')
json.dump({'changed':changed,'dropped':sorted(DROP),'total':len(out)}, open(os.path.join(T,'tmp/sentence-fix-report.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'changed':len(changed),'dropped':len(DROP),'total':len(out)}, ensure_ascii=False))
