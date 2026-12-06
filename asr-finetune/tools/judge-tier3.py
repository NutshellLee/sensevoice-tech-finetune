# -*- coding: utf-8 -*-
"""按计划 8.1 判定第 3 档候选：AISHELL <= 3.25、CS <= 8.5、场景 <= 3.35 三套全过才采用。
用法: python judge-tier3.py <tier3-results.json> <verdict.json>
"""
import json, sys
TH = {'aishell': 3.25, 'cs': 8.5, 'scene': 3.35}
src, dst = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding='utf-8'))
cands = d['candidates']
rows = []
for tag, c in cands.items():
    cer = c.get('cer', {})
    if 'error' in c or not cer:
        rows.append({'tag': tag, 'error': c.get('error', 'no result')}); continue
    vals = {k: round(cer[k] * 100, 2) for k in TH if k in cer}
    gaps = {k: round(vals[k] - TH[k], 2) for k in vals}
    worst = max(gaps.values()) if gaps else None
    rows.append({'tag': tag, 'epochs': c.get('epochs'), 'cer_pct': vals, 'gap_pct': gaps,
                 'worst_gap': worst, 'pass': bool(gaps) and worst <= 0,
                 'techtest': round(cer['techtest']*100, 2) if 'techtest' in cer else None,
                 'tech3test': round(cer['tech3test']*100, 2) if 'tech3test' in cer else None})
ok = [r for r in rows if r.get('pass')]
rows.sort(key=lambda r: (r.get('worst_gap') if r.get('worst_gap') is not None else 999))
verdict = {'thresholds': TH, 'rows': rows, 'adopt': rows[0]['tag'] if rows and rows[0].get('worst_gap') is not None else None,
           'pass_any': bool(ok), 'pass_tags': [r['tag'] for r in ok]}
json.dump(verdict, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(verdict, ensure_ascii=False, indent=1))
