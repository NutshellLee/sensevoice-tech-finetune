# -*- coding: utf-8 -*-
"""合并分片评测结果。用法: python merge-eval.py <out.json> <chunk1.json> <chunk2.json> ..."""
import json, sys
out = sys.argv[1]; rows = []; n = err = ln = 0
for p in sys.argv[2:]:
    d = json.load(open(p, encoding='utf-8-sig'))
    rows += d['rows']; n += d['summary']['n']
    err += d['summary']['totErr']; ln += d['summary']['totLen']
json.dump({'summary': {'n': n, 'cer': round(err/max(1, ln), 4), 'totErr': err, 'totLen': ln},
           'rows': rows}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'n': n, 'cer': round(err/max(1, ln), 4)}, ensure_ascii=False))
