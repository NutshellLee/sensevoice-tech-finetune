# -*- coding: utf-8 -*-
"""按模型原生形态归一化标签：中文连写、英文词前后带空格、无标点、数字中文。"""
import re

CJK_PUNCT = re.compile(r'[\u3000-\u303f\uff01-\uff65]')
ASCII_PUNCT = re.compile(r'[\x00-\x2f\x3a-\x40\x5b-\x60\x7b-\x7f]')
CN_DIGITS = '零一二三四五六七八九'

def num_to_cn(s):
    """独立数字按数量级读成中文：400->四百、1435->一千四百三十五、15->十五。
    超过 4 位的串（编号、日期）按位读。"""
    if len(s) > 4:
        return ''.join(CN_DIGITS[int(c)] for c in s)
    n = int(s)
    if n == 0: return '零'
    units = ['', '十', '百', '千']
    ds = [int(c) for c in s]
    out, zero = '', False
    for i, d in enumerate(ds):
        pos = len(ds) - 1 - i
        if d == 0:
            zero = True
            continue
        if zero and out: out += '零'
        zero = False
        out += CN_DIGITS[d] + units[pos]
    if out.startswith('一十'): out = out[1:]
    return out

TERM_FIX = []

def normalize(text):
    t = text
    # 数字区间的连字符要读成「到」，否则两头的数字会被连成一串
    t = re.sub(r'(?<![A-Za-z0-9])(\d+(?:\.\d+)?)\s*[-~\u2014]\s*(\d+(?:\.\d+)?)(?![A-Za-z0-9])', r'\1到\2', t)
    # 小数先转成「点」读法，必须排在去标点之前，否则小数点会被当词边界拆开
    t = re.sub(r'(?<![A-Za-z0-9])(\d+)\.(\d+)(?![A-Za-z0-9])',
               lambda m: num_to_cn(m.group(1)) + '点' + ''.join(CN_DIGITS[int(c)] for c in m.group(2)), t)
    # 中文标点：两侧都是英文字母时变空格，否则删
    t = CJK_PUNCT.sub(lambda m: ' ' if (m.start() > 0 and m.end() < len(t) and t[m.start()-1].isascii() and t[m.start()-1].isalpha() and t[m.end()].isascii() and t[m.end()].isalpha()) else '', t)
    # ASCII 标点一律当词边界
    t = ASCII_PUNCT.sub(' ', t)
    # 独立数字（不贴字母）转中文
    t = re.sub(r'(?<![A-Za-z0-9])\d+(?![A-Za-z0-9])', lambda m: num_to_cn(m.group()), t)
    t = t.lower()
    tokens = re.findall(r'[\u4e00-\u9fff]|[a-z0-9]+', t)
    out = []
    prev_en = None
    for tok in tokens:
        is_en = bool(re.fullmatch(r'[a-z0-9]+', tok))
        if prev_en is not None and (is_en or prev_en):
            out.append(' ')
        out.append(tok)
        prev_en = is_en
    out = ''.join(out).strip()
    for a, b in TERM_FIX:
        out = out.replace(a, b)
    out = re.sub(r'(qwen|yolov|fp)\s+(一六|三十二|三|六)', r'\1\2', out)
    out = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', out)
    return out