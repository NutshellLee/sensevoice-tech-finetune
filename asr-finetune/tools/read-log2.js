const fs = require('fs');
for (const p of process.argv.slice(2)) {
  const lines = fs.readFileSync(p, 'utf8').split('\n');
  const hits = lines.filter(l => l.includes('参考文本') || l.includes('目标文本') || l.includes('实际输入')).slice(0, 3);
  console.log('== ' + p.split('\\').pop());
  for (const h of hits) console.log(h.trim().slice(0, 160));
}
