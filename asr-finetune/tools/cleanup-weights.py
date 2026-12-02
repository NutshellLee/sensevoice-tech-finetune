# -*- coding: utf-8 -*-
"""按交接单第 7 节清理作废权重：只删清单内目录/文件，删前打印清单。"""
import os, shutil, glob
R = 'D:/Study/asr-finetune/06-runs'
keep7 = {'model.pt.ep3','model.pt.ep5','model.pt.ep6'}
plan = []
# sensevoice-7：只留 ep3/ep5/ep6
for p in glob.glob(os.path.join(R,'sensevoice-7','model.pt*')):
    if os.path.basename(p) not in keep7: plan.append(p)
for d in ('sensevoice-7-ep5','sensevoice-7-ep11','sensevoice-7-ep13','sensevoice-7-ep15'):
    p = os.path.join(R,d)
    if os.path.exists(p): plan.append(p)
for d in ('sensevoice-8','sensevoice-9','sensevoice-10','sensevoice-11','sensevoice-12','sensevoice-13'):
    p = os.path.join(R,d)
    if os.path.exists(p): plan.append(p)
for d in ('.\_mixed_stage','.\_scan_stage','.\_scan_stage2'):
    p = os.path.join(R,'_scan_stage') if False else os.path.join(R, d.replace('.\\',''))
    if os.path.exists(p): plan.append(p)
for p in glob.glob(os.path.join(R,'._avg_*')) + glob.glob(os.path.join(R,'_avg_*')):
    plan.append(p)
def size(p):
    if os.path.isfile(p): return os.path.getsize(p)
    s = 0
    for root,_,files in os.walk(p):
        for f in files: s += os.path.getsize(os.path.join(root,f))
    return s
total = sum(size(p) for p in plan)
for p in sorted(plan): print('DEL', p, round(size(p)/1e9,2), 'GB')
print('TOTAL', round(total/1e9,1), 'GB')
if os.environ.get('EXEC','') == '1':
    for p in plan:
        if os.path.isdir(p): shutil.rmtree(p, ignore_errors=True)
        elif os.path.isfile(p): os.remove(p)
    print('DELETED')
