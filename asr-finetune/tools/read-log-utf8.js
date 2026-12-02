const fs = require('fs');
const p = process.argv[2];
const lines = fs.readFileSync(p, 'utf8').split('\n');
for (const l of lines.slice(0, 30)) {
  if (l.includes('实际输入') || l.includes('参考') || l.includes('版本') || l.includes('prompt') || l.includes('LOADING') || l.includes('READY')) console.log(l.slice(0, 200));
}
