// 第 1 档训练集 2000 条生成器：从 user-texts-clean.txt 抽样、清洗、去重、标签规范化；与场景集按 sourceLine 互斥。
// 规则来自 D:\Study\ASR微调数据集计划.md 3.1/3.2/3.4/3.5/8.2。
import fs from 'node:fs';
import path from 'node:path';

const SRC = 'D:\\Study\\asr-test\\user-texts-clean.txt';
const OUT_DIR = 'D:\\Study\\asr-finetune\\01-sentences';
const args = Object.fromEntries(process.argv.slice(2).map((a) => {
  const m = a.match(/^--([^=]+)=(.*)$/);
  return m ? [m[1], m[2]] : [a.replace(/^--/, ''), true];
}));
const LIMIT = Number(args.limit || 2000);
const SEED = Number(args.seed || 20261201);
const OUT = args.out || path.join(OUT_DIR, 'train-manifest.jsonl');
const STATS = args.stats || path.join(OUT_DIR, 'train-build-stats.json');
const SAMPLE = args.sample ? Number(args.sample) : 0;

// ---------- seeded rng ----------
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rng = mulberry32(SEED);
function shuffle(arr) {
  for (let i = arr.length - 1; i > 0; i -= 1) {
    const j = Math.floor(rng() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

// ---------- text filters ----------
const CJK = /[\u4e00-\u9fff]/;
const CJK_ALL = /[\u4e00-\u9fff]/g;
const reasons = {};
function reject(reason) { reasons[reason] = (reasons[reason] || 0) + 1; return false; }

function isCandidate(raw) {
  if (!raw) return reject('empty');
  if (raw.length > 200) return reject('too_long_200');
  if (raw.length < 6) return reject('too_short_6');
  if (!CJK.test(raw)) return reject('no_chinese');
  const cjk = (raw.match(CJK_ALL) || []).length;
  if (cjk / raw.length < 0.3) return reject('cjk_ratio_lt_30');
  if (/[A-Za-z]:[\\/]/.test(raw) || /\\/.test(raw)) return reject('windows_path');
  if (/^\s*[A-Za-z][).、]\s*/.test(raw)) return reject('leading_letter_paren');
  if (/^\s*[一二三四五六七八九十百]+、/.test(raw)) return reject('leading_cn_number');
  if (/[A-Za-z]\d|\d[A-Za-z]/.test(raw)) return reject('alnum_code');
  if (/\d+\s*[-_~—]\s*[A-Za-z0-9]/.test(raw)) return reject('code_id');
  if (/\.\w{1,6}\b/.test(raw)) return reject('file_ext');
  if (/\d+\s*[-~—]\s*\d+/.test(raw)) return reject('numeric_range');
  if (/\bXX\b|某某|××/.test(raw)) return reject('placeholder');
  if (/^(只做|只写|只输出|先做|先读|先看|记住|注意|规则|要求|素材|任务|步骤)[：:]/.test(raw)) return reject('meta_imperative');
  if (/字左右|字上下/.test(raw)) return reject('meta_length');
  if (/https?:\/\//i.test(raw)) return reject('url');
  if (/\\u[0-9a-fA-F]{4}/.test(raw)) return reject('escape_dump');
  if (/[{}<>`]|```|=>|<\/?[a-z]+>/i.test(raw)) return reject('code_markup');
  if (/\|/.test(raw)) return reject('pipe_table');
  if (/[【】]/.test(raw)) return reject('bracket_label');
  if (/\//.test(raw)) return reject('slash');
  if (/^\s*(#{1,6}\s|[-*+>]\s|\d+[.)]\s|\|)/.test(raw)) return reject('markdown_list');
  if (/\*\*|__|~~/.test(raw)) return reject('markdown_emphasis');
  if (/\[[^\]]{0,60}\]/.test(raw) && (raw.match(/\[/g) || []).length > 2) return reject('bracket_dump');
  if (/(Time sampled|Browser time zone|MenuItem|actions=|tool_call|tool_result|system-reminder)/i.test(raw)) return reject('tool_dump');
  if (/^\s*\d+\s+/.test(raw)) return reject('leading_number_item');
  if (/^\s*\d+\s*[)）、.．]/.test(raw)) return reject('leading_number_punct');
  if (/^\s*[A-Za-z]\s+/.test(raw)) return reject('leading_letter_item');
  if (/(最多|至少|不超过|不少于|以内|不小于)\s*\d+\s*(条|字|句|个|页|分钟|秒|项)/.test(raw)) return reject('meta_quota');
  if (/(字以内|条以内|句以内|字数|逐条列|每条一句|原文不超过|输出格式)/.test(raw)) return reject('meta_format');
  if (/[：:]\s*$/.test(raw)) return reject('trailing_colon');
  if (/^(卡点|结论|要求|规则|格式|步骤|任务|输出|输入|背景|目标|注意)[：:]/.test(raw)) return reject('meta_label');
  if (/(.)\1{8,}/.test(raw)) return reject('char_noise');
  const stripped = raw.replace(/[\s\p{P}\p{S}]/gu, '');
  if (stripped.length < 4) return reject('punct_only');
  return true;
}

// ---------- label normalisation ----------
function toHalfWidth(s) {
  return s.replace(/[\uFF01-\uFF5E]/g, (ch) => String.fromCharCode(ch.charCodeAt(0) - 0xFEE0)).replace(/\u3000/g, ' ');
}
const DIGITS = '零一二三四五六七八九';
function fourToChinese(n) {
  const units = ['', '十', '百', '千'];
  let out = '';
  let zero = false;
  for (let i = 3; i >= 0; i -= 1) {
    const p = 10 ** i;
    const d = Math.floor(n / p) % 10;
    if (d === 0) {
      if (out) zero = true;
    } else {
      if (zero) { out += '零'; zero = false; }
      out += DIGITS[d] + units[i];
    }
  }
  return out;
}
function intToChinese(n) {
  if (n === 0) return '零';
  if (n < 10000) return fourToChinese(n).replace(/^一十/, '十');
  const high = Math.floor(n / 10000);
  const low = n % 10000;
  let out = intToChinese(high) + '万';
  if (low === 0) return out;
  if (low < 1000) out += '零';
  return out + fourToChinese(low);
}
function digitByDigit(n) {
  return String(n).split('').map((d) => DIGITS[Number(d)]).join('');
}
const GPU_MODELS = new Set(['1080', '1660', '2060', '2070', '2080', '3060', '3070', '3080', '3090', '4060', '4070', '4080', '4090', '5060', '5070', '5080', '5090']);
function convertNumberToken(token, rest) {
  if (token.includes('.')) {
    const [a, b] = token.split('.');
    return intToChinese(Number(a)) + '点' + b.split('').map((d) => DIGITS[Number(d)]).join('');
  }
  const n = Number(token);
  if (!Number.isSafeInteger(n)) return token;
  if (GPU_MODELS.has(token)) return digitByDigit(token);
  if (/^\d{4}$/.test(token) && /^年/.test(rest)) return digitByDigit(token);
  if (/^0\d+/.test(token)) return digitByDigit(token);
  return intToChinese(n);
}
function normalizeLabel(raw) {
  let s = toHalfWidth(raw);
  s = s.replace(/(\d+(?:\.\d+)?)\s*[%％]/g, '百分之$1');
  s = s.replace(/(?<![A-Za-z0-9])(\d+(?:\.\d+)?)(?![A-Za-z0-9])/g, (m, num, offset, whole) => {
    const rest = whole.slice(offset + m.length);
    return convertNumberToken(num, rest);
  });
  s = s.replace(/[A-Za-z]+/g, (w) => w.toLowerCase());
  s = s.replace(/([\u4e00-\u9fff])([a-z])/g, '$1 $2');
  s = s.replace(/([a-z])([\u4e00-\u9fff])/g, '$1 $2');
  s = s.replace(/[\p{P}\p{S}]/gu, ' ');
  s = s.replace(/\s+/g, ' ').trim();
  return s;
}

// ---------- dedup (MinHash + LSH, 3-gram Jaccard) ----------
const HASH_COUNT = 48;
const BAND_COUNT = 16;
const ROWS = HASH_COUNT / BAND_COUNT;
const seeds = Array.from({ length: HASH_COUNT }, (_, i) => (Math.imul(i + 1, 2654435761) >>> 0));
function hashShingle(str, seed) {
  let h = (2166136261 ^ seed) >>> 0;
  for (let i = 0; i < str.length; i += 1) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}
function shingleSet(text) {
  const set = new Set();
  for (let i = 0; i + 3 <= text.length; i += 1) set.add(text.slice(i, i + 3));
  return set;
}
function minhash(shingles) {
  const sig = new Array(HASH_COUNT);
  for (let k = 0; k < HASH_COUNT; k += 1) {
    let min = 0xffffffff;
    for (const sh of shingles) {
      const h = hashShingle(sh, seeds[k]);
      if (h < min) min = h;
    }
    sig[k] = min;
  }
  return sig;
}
function bandKeys(sig) {
  const keys = [];
  for (let b = 0; b < BAND_COUNT; b += 1) {
    keys.push(b + ':' + sig.slice(b * ROWS, (b + 1) * ROWS).join(','));
  }
  return keys;
}
function jaccard(a, b) {
  let inter = 0;
  for (const x of a) if (b.has(x)) inter += 1;
  return inter / (a.size + b.size - inter);
}

// ---------- main ----------
const lines = fs.readFileSync(SRC, 'utf8').split(/\r?\n/);
const candidates = [];
for (let i = 0; i < lines.length; i += 1) {
  const raw = lines[i].trim();
  if (!isCandidate(raw)) continue;
  const textLabel = normalizeLabel(raw);
  if (!textLabel || textLabel.length < 4) { reject('label_too_short'); continue; }
  candidates.push({
    sourceLine: i + 1,
    raw,
    text_label: textLabel,
    hasEnglish: /[A-Za-z]{2,}/.test(raw),
  });
}
console.log('candidates:', candidates.length, JSON.stringify(reasons));

// 训练集与场景集按源行互斥，避免训练/测试同源
const sceneManifest = 'D:\\Study\\asr-finetune\\05-test\\scene-1500\\manifest.jsonl';
const usedLines = new Set();
if (fs.existsSync(sceneManifest)) {
  for (const line of fs.readFileSync(sceneManifest, 'utf8').split(/\r?\n/)) {
    if (line.trim()) usedLines.add(JSON.parse(line).sourceLine);
  }
}
const extraExclude = (args.exclude ? String(args.exclude).split(',') : []);
for (const f of extraExclude) {
  const p = f.includes('\\') || f.includes('/') ? f : 'D:\\Study\\asr-finetune\\01-sentences\\' + f;
  if (!fs.existsSync(p)) { console.log('exclude missing', p); continue; }
  let n = 0;
  for (const line of fs.readFileSync(p, 'utf8').split(/\r?\n/)) {
    if (!line.trim()) continue;
    const o = JSON.parse(line);
    if (o.sourceLine != null) { usedLines.add(o.sourceLine); n += 1; }
  }
  console.log('excluded from', p, n);
}
const beforeExclude = candidates.length;
const kept = candidates.filter((c) => !usedLines.has(c.sourceLine));
candidates.length = 0;
candidates.push(...kept);
console.log('after excluding scene lines:', candidates.length, 'removed', beforeExclude - candidates.length);

const englishQuota = Math.round(LIMIT * 0.3);
const selected = [];
const englishSelected = [];
const bucketMap = new Map();
const selectedSets = [];

function findNearDup(set, sig) {
  const keys = bandKeys(sig);
  const seen = new Set();
  for (const key of keys) {
    const list = bucketMap.get(key);
    if (!list) continue;
    for (const idx of list) {
      if (seen.has(idx)) continue;
      seen.add(idx);
      if (jaccard(set, selectedSets[idx]) > 0.7) return idx;
    }
  }
  return -1;
}
function addSelected(item, set, sig) {
  const idx = selected.length;
  selected.push(item);
  selectedSets.push(set);
  for (const key of bandKeys(sig)) {
    if (!bucketMap.has(key)) bucketMap.set(key, []);
    bucketMap.get(key).push(idx);
  }
}
// 场景集文本建 LSH 桶，训练句与测试句相似度超 0.7 一律剔除
const sceneTexts = [];
if (fs.existsSync(sceneManifest)) {
  for (const line of fs.readFileSync(sceneManifest, 'utf8').split(/\r?\n/)) {
    if (!line.trim()) continue;
    const o = JSON.parse(line);
    sceneTexts.push((o.text_label || '').replace(/\s+/g, ''));
  }
}
const sceneBuckets = new Map();
for (const t of sceneTexts) {
  if (!t) continue;
  const s = shingleSet(t);
  for (const key of bandKeys(minhash(s))) {
    if (!sceneBuckets.has(key)) sceneBuckets.set(key, []);
    sceneBuckets.get(key).push(s);
  }
}
function conflictsScene(set) {
  const seen = new Set();
  for (const key of bandKeys(minhash(set))) {
    const list = sceneBuckets.get(key);
    if (!list) continue;
    for (const ref of list) {
      if (seen.has(ref)) continue;
      seen.add(ref);
      if (jaccard(set, ref) > 0.7) return true;
    }
  }
  return false;
}

function tryAdd(item) {
  const normalized = item.text_label.replace(/\s+/g, '');
  if (normalized.length < 4) return false;
  const set = shingleSet(normalized);
  if (conflictsScene(set)) { reject('scene_overlap'); return false; }
  const sig = minhash(set);
  if (findNearDup(set, sig) !== -1) return false;
  addSelected(item, set, sig);
  if (item.hasEnglish) englishSelected.push(item);
  return true;
}

// 术语三层配额：ASR术语清单里带跨会话次数的词，按次数分 50/100/200
const TERM_MD = 'D:\\Study\\ASR术语清单.md';
const termCounts = new Map();
for (const line of fs.readFileSync(TERM_MD, 'utf8').split(/\r?\n/)) {
  if (!line.startsWith('[原话]')) continue;
  for (const m of line.matchAll(/([^\s、，,()（）]+)\((\d+)\)/g)) termCounts.set(m[1], Number(m[2]));
}
const ranked = [...termCounts.entries()].sort((a, b) => b[1] - a[1]);
const L1 = new Set(ranked.slice(0, 50).map((x) => x[0]));
const L2 = new Set(ranked.slice(50, 150).map((x) => x[0]));
// 三级：带次数词表的其余部分 + 清单里 [补] 组的前 200 个词
const extra = [];
for (const line of fs.readFileSync(TERM_MD, 'utf8').split(/\r?\n/)) {
  if (!line.startsWith('[补]')) continue;
  for (const w of line.replace('[补]', '').split(/[、,，;；\s]+/)) {
    const t = w.trim();
    if (t && t.length >= 2) extra.push(t);
  }
}
const L3 = new Set([...ranked.slice(150, 350).map((x) => x[0]), ...extra.slice(0, 200)]);
const targets = new Map();
for (const w of L1) targets.set(w, 17);
for (const w of L2) targets.set(w, 5);
for (const w of L3) targets.set(w, 2);
const seenTerm = new Map();
const missTerms = [];
function hitTerms(item) {
  const hits = [];
  for (const w of targets.keys()) {
    if (item.raw.includes(w) || item.text_label.includes(w.toLowerCase())) hits.push(w);
  }
  return hits;
}
function termScore(item) {
  let s = 0;
  for (const w of hitTerms(item)) {
    const left = (targets.get(w) || 0) - (seenTerm.get(w) || 0);
    if (left > 0) s += left * (L1.has(w) ? 3 : 1);
  }
  return s;
}
const scored = shuffle([...candidates]).map((c, i) => ({ c, i, s: termScore(c) }));
scored.sort((a, b) => b.s - a.s || a.i - b.i);
const englishScored = scored.filter((x) => x.c.hasEnglish);
const chineseScored = scored.filter((x) => !x.c.hasEnglish);
function addWithTerms(item) {
  if (!tryAdd(item)) return false;
  for (const w of hitTerms(item)) seenTerm.set(w, (seenTerm.get(w) || 0) + 1);
  return true;
}
for (const { c } of englishScored) {
  if (englishSelected.length >= englishQuota) break;
  addWithTerms(c);
}
for (const { c } of chineseScored) {
  if (selected.length >= LIMIT) break;
  if (!addWithTerms(c)) continue;
}
console.log('term pass selected:', selected.length, 'english:', englishSelected.length);
for (const [w, t] of targets) {
  const n = seenTerm.get(w) || 0;
  if (n < t) missTerms.push(w + ':' + n + '/' + t);
}

const englishPool = shuffle(candidates.filter((c) => c.hasEnglish));
const chinesePool = shuffle(candidates.filter((c) => !c.hasEnglish));
for (const item of englishPool) {
  if (englishSelected.length >= englishQuota) break;
  tryAdd(item);
}
for (const item of chinesePool) {
  if (selected.length >= LIMIT) break;
  tryAdd(item);
}
if (selected.length < LIMIT) {
  for (const item of englishPool) {
    if (selected.length >= LIMIT) break;
    if (!selected.includes(item)) tryAdd(item);
  }
}
if (englishSelected.length < englishQuota) {
  console.log('WARN english quota unmet:', englishSelected.length + '/' + englishQuota);
}
console.log('pools selected: english ' + englishSelected.length + ', total ' + selected.length);

// ---- proper noun quota (plan 3.3.2) ----
const NOUNS = ['sensevoice', 'aishell', 'sherpa-onnx', 'funasr', 'onnx', 'int8', 'paraformer', 'cuda'];
const perNounQuota = LIMIT >= 1000 ? 5 : Math.max(2, Math.round((5 * LIMIT) / 1000));
function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\selected.sort((a, b) => a.sourceLine - b.sourceLine);'); }
function nounHit(item, w) { return item.text_label.toLowerCase().includes(w); }
const nounStats = {};
for (const w of NOUNS) {
  let have = selected.filter((it) => nounHit(it, w)).length;
  if (have < perNounQuota) {
    for (const item of candidates) {
      if (have >= perNounQuota) break;
      if (selected.includes(item)) continue;
      if (!nounHit(item, w)) continue;
      if (tryAdd(item) !== false) have += 1;
    }
  }
  nounStats[w] = have;
}
while (selected.length > LIMIT) {
  const idx = selected.findIndex((it) => !NOUNS.some((w) => nounHit(it, w)));
  if (idx < 0) break;
  selected.splice(idx, 1);
}
console.log('noun coverage:', JSON.stringify(nounStats));
const shortfall = NOUNS.filter((w) => (nounStats[w] || 0) < perNounQuota);
if (shortfall.length) { console.log('ERROR noun quota unmet:', shortfall.join(',')); }
selected.sort((a, b) => a.sourceLine - b.sourceLine);
const rows = selected.map((item, i) => ({
  id: 'train-' + String(i + 1).padStart(4, '0'),
  sourceLine: item.sourceLine,
  raw: item.raw,
  text_label: item.text_label,
  text_tts: item.raw,
  hasEnglish: item.hasEnglish,
  chars: [...item.text_label].length,
}));

const lengths = rows.map((r) => r.chars).sort((a, b) => a - b);
const stats = {
  seed: SEED,
  limit: LIMIT,
  candidates: candidates.length,
  selected: rows.length,
  english: rows.filter((r) => r.hasEnglish).length,
  englishRatio: rows.length ? +(rows.filter((r) => r.hasEnglish).length / rows.length).toFixed(4) : 0,
  chars: {
    min: lengths[0],
    median: lengths[Math.floor(lengths.length / 2)],
    mean: +(lengths.reduce((a, b) => a + b, 0) / lengths.length).toFixed(1),
    p90: lengths[Math.floor(lengths.length * 0.9)],
    max: lengths[lengths.length - 1],
  },
  rejected: reasons,
  noun_coverage: nounStats,
};
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, rows.map((r) => JSON.stringify(r)).join('\n') + '\n', 'utf8');
fs.writeFileSync(STATS, JSON.stringify(stats, null, 2), 'utf8');
console.log('wrote', OUT, rows.length, 'rows');
console.log(JSON.stringify(stats, null, 1));
const show = SAMPLE || 8;
for (const r of rows.slice(0, show)) {
  console.log(r.id, '|', r.raw);
  console.log('   label:', r.text_label, '| en:', r.hasEnglish);
}