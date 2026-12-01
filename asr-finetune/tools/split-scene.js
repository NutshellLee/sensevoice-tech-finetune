// 把场景集 1500 条按确定性规则切成两份，供两个 TTS 引擎各合成一半。
// 输入: 05-test/scene-1500/manifest.jsonl
// 输出: 02-tts/split/gpt.jsonl (750), 02-tts/split/index.jsonl (750)
// 规则: 按行号奇偶交替分配，保证含英文比例在两边接近；喂给 TTS 的文本用 text_tts（带标点）。
const fs = require('fs');
const path = require('path');
const ROOT = 'D:\\Study\\asr-finetune';
const IN = path.join(ROOT, '05-test', 'scene-1500', 'manifest.jsonl');
const OUTDIR = path.join(ROOT, '02-tts', 'split');
fs.mkdirSync(OUTDIR, { recursive: true });

const lines = fs.readFileSync(IN, 'utf8').split(/\r?\n/).filter(Boolean);
const gpt = [], idx = [];
lines.forEach((line, i) => {
  const o = JSON.parse(line);
  const rec = { id: o.id, text: o.text_tts };
  (i % 2 === 0 ? gpt : idx).push(rec);
});
const write = (f, arr) => fs.writeFileSync(path.join(OUTDIR, f),
  arr.map(x => JSON.stringify(x)).join('\n') + '\n', 'utf8');
write('gpt.jsonl', gpt);
write('index.jsonl', idx);

const eng = arr => arr.filter(x => /[A-Za-z]{2,}/.test(x.text)).length;
console.log(JSON.stringify({
  total: lines.length,
  gpt: { n: gpt.length, english: eng(gpt) },
  index: { n: idx.length, english: eng(idx) },
  outDir: OUTDIR
}, null, 2));
