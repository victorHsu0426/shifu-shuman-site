# -*- coding: utf-8 -*-
"""建立「與師父對話」用的知識庫索引。
來源：E:\\誌麟\\見額法師\\arcrun知識庫\\*.md（逐字稿）
產出：_kb/chunks.json（sources + chunks），供 Netlify 函式檢索。
"""
import os, re, json

SRC = r'E:\誌麟\見額法師\arcrun知識庫'
OUT_DIR = r'C:\Users\USER\OneDrive\opencode\shifu-shuman-site\_kb'
os.makedirs(OUT_DIR, exist_ok=True)
CJK = '\u4e00-\u9fff'

NOISE = [
    r'\(見額法師[_\s]*講授\)', r'（見額法師[_\s]*講授）',
    r'【CC[_\s]*繁簡字幕】', r'\[CC[_\s]*繁簡字幕\]',
    r'\(見額法師\)', r'（見額法師）',
]


def clean_text(t):
    t = re.sub(r'(?<=[%s])\s+(?=[%s])' % (CJK, CJK), '', t)
    t = re.sub(r'\s+', ' ', t).replace('\u3000', '')
    return t.strip()


def clean_label(fn):
    s = fn
    s = re.sub(r'\.md$', '', s, flags=re.I)
    s = re.sub(r'\.(mp3|pdf)$', '', s, flags=re.I)
    s = s.replace('_', ' ')
    s = re.sub(r'^\s*\d+[-_]?\d*\s*', '', s)      # 開頭編號
    for p in NOISE:
        s = re.sub(p, '', s)
    # MMDDYYYY → YYYY-MM-DD
    m = re.search(r'\b(\d{2})(\d{2})(\d{4})\b', s)
    date = ''
    if m:
        mm, dd, yy = m.group(1), m.group(2), m.group(3)
        if 1 <= int(mm) <= 12 and 1 <= int(dd) <= 31:
            date = '%s-%s-%s' % (yy, mm, dd)
            s = s[:m.start()] + s[m.end():]
    s = re.sub(r'\s+', ' ', s).strip(' -_')
    s = s.replace('--', '｜')
    if date:
        s = '%s（%s）' % (s, date)
    return s or fn


def main():
    files = sorted(f for f in os.listdir(SRC) if f.lower().endswith('.md'))
    sources, sidx, chunks = [], {}, []
    for fn in files:
        raw = open(os.path.join(SRC, fn), encoding='utf-8', errors='replace').read()
        raw = re.sub(r'^#.*\n', '', raw, count=1)
        txt = clean_text(raw)
        if len(txt) < 120:
            continue
        label = clean_label(fn)
        if label not in sidx:
            sidx[label] = len(sources)
            sources.append(label)
        si = sidx[label]
        buf, size = [], 0
        for s in re.split(r'(?<=[。！？])', txt):
            s = s.strip()
            if not s:
                continue
            buf.append(s)
            size += len(s)
            if size >= 420:
                chunks.append([si, ''.join(buf)])
                buf, size = [], 0
        if buf and size > 80:
            chunks.append([si, ''.join(buf)])

    blob = json.dumps({'sources': sources, 'chunks': chunks},
                      ensure_ascii=False, separators=(',', ':'))
    path = os.path.join(OUT_DIR, 'chunks.json')
    open(path, 'w', encoding='utf-8').write(blob)
    print('sources=%d chunks=%d size=%.2fMB -> %s'
          % (len(sources), len(chunks), len(blob.encode('utf-8')) / 1e6, path), flush=True)
    for s in sources[:8]:
        print('  •', s, flush=True)


if __name__ == '__main__':
    main()
