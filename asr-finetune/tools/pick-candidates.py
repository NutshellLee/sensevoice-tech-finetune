# -*- coding: utf-8 -*-
"""按计划 7.2.2/7.2.3 从混合子集打分结果里选候选：最优单轮 + 前3/前5/前10 平均。
用法: python pick-candidates.py <scan.json> <out.json>
"""
import json, sys
rows = json.load(open(sys.argv[1], encoding='utf-8'))
rows.sort(key=lambda r: r['score'], reverse=True)
eps = [r['ep'] for r in rows]
out = {
    'ranked': [{'ep': r['ep'], 'score': r['score'], 'aishell': r['aishell'], 'cs': r['cs'], 'scene': r['scene']} for r in rows],
    'single': eps[0],
    'avg3': eps[:3],
    'avg5': eps[:5],
    'avg10': eps[:10],
}
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'single': out['single'], 'avg3': out['avg3'], 'avg5': out['avg5'], 'avg10': out['avg10']}, ensure_ascii=False))
