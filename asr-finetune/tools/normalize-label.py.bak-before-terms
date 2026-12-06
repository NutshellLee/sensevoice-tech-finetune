# -*- coding: utf-8 -*-
"""按模型原生形态归一化标签：中文连写、英文词前后带空格、无标点、数字中文。"""
import re

CJK_PUNCT = re.compile(r'[\u3000-\u303f\uff01-\uff65]')
ASCII_PUNCT = re.compile(r'[\x00-\x2f\x3a-\x40\x5b-\x60\x7b-\x7f]')
CN_DIGITS = '零一二三四五六七八九'

def num_to_cn(s):
    n = int(s)
    if n < 10: return CN_DIGITS[n]
    if n < 20: return '十' + (CN_DIGITS[n % 10] if n % 10 else '')
    if n < 100:
        return CN_DIGITS[n // 10] + '十' + (CN_DIGITS[n % 10] if n % 10 else '')
    return ''.join(CN_DIGITS[int(c)] for c in s)

TERM_FIX = [('2pass', '二pass'), ('pm2', 'pm二'), ('fp16', 'fp一六'), ('fp32', 'fp三十二'), ('qwen3', 'qwen三'), ('yolov6', 'yolov六')]

def normalize(text):
    t = text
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