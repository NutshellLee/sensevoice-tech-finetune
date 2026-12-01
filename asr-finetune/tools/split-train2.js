// 把 2000 条训练句按行号奇偶分给两个引擎，并切 150 条一块。
const fs = require('fs');
const path = require('path');
const ROOT = 'D:\\Study\\asr-finetune';
const IN = path.join(ROOT, '01-sentences', 'train2-manifest.jsonl');
const OUT = path.join(ROOT, '02-tts', 'split-train2');
fs.mkdirSync(path.join(OUT, 'chunks'), { recursive: true });
const lines = fs.readFileSync(IN, 'utf8').split(/\r?\n/).filter(Boolean);
const gpt = [], idx = [];
lines.forEach((line, i) => {
  const o = JSON.parse(line);
  (i % 2 === 0 ? gpt : idx).push({ id: o.id, text: o.text_tts });
});
const writeJsonl = (p, rows) => fs.writeFileSync(p, rows.map((r) => JSON.stringify(r)).join('\n') + '\n', 'utf8');
writeJsonl(path.join(OUT, 'gpt.jsonl'), gpt);
writeJsonl(path.join(OUT, 'index.jsonl'), idx);
const chunk = 150;
for (const [name, rows] of [['gpt', gpt], ['index', idx]]) {
  let n = 0;
  for (let i = 0; i < rows.length; i += chunk) {
    n += 1;
    writeJsonl(path.join(OUT, 'chunks', name + '-' + String(n).padStart(2, '0') + '.jsonl'), rows.slice(i, i + chunk));
  }
}
console.log(JSON.stringify({ total: lines.length, gpt: gpt.length, index: idx.length }));
