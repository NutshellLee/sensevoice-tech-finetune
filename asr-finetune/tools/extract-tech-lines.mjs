import fs from 'node:fs';
import path from 'node:path';
const ROOT = 'D:\\Study';
const NOUNS = ['sensevoice','aishell','sherpa','onnx','funasr','int8','paraformer','cuda'];
const seen = new Set();
const out = [];
const files = fs.readdirSync(ROOT).filter((f) => /\.(md|txt)$/i.test(f)).map((f) => path.join(ROOT, f));
for (const p of files) {
  if (p.includes('user-texts-clean')) continue;
  let txt = '';
  try { txt = fs.readFileSync(p, 'utf8'); } catch { continue; }
  for (const seg of txt.split(/[\n。！？]/)) {
    const s = seg.trim();
    if (s.length < 8 || s.length > 200) continue;
    const low = s.toLowerCase();
    if (!NOUNS.some((w) => low.includes(w))) continue;
    if (!/[\u4e00-\u9fff]/.test(s)) continue;
    if (/[A-Za-z]:[\\/]|https?:\/\//.test(s)) continue;
    if (seen.has(s)) continue;
    seen.add(s); out.push(s);
  }
}
fs.writeFileSync(path.join(ROOT, 'asr-finetune', 'tmp', 'tech-lines.txt'), out.join('\n') + '\n', 'utf8');
const stat = {};
for (const w of NOUNS) stat[w] = out.filter((s) => s.toLowerCase().includes(w)).length;
console.log(JSON.stringify({ files: files.length, lines: out.length, stat }));
