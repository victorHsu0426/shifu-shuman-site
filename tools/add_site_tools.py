# -*- coding: utf-8 -*-
"""把全站工具 js/site.js 插進各頁的 </head> 之前（可重複執行）。

用法：python tools/add_site_tools.py
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_FILES = {'faxun.html', 'jiane.html', 'juejian.html', 'juelv.html', 'jueyin.html'}
SKIP_RE = re.compile(r'-LAPTOP-[A-Z0-9]+\.html$|\.sync-conflict', re.I)

added, skipped = [], []

for path in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
    rel = os.path.relpath(path, ROOT)
    base = os.path.basename(rel)
    if base in SKIP_FILES or SKIP_RE.search(rel):
        skipped.append(rel)
        continue
    s = open(path, encoding='utf-8').read()
    if 'js/site.js' in s:
        continue
    depth = rel.count(os.sep)
    tag = '<script src="%sjs/site.js" defer></script>\n' % ('../' * depth)
    if '</head>' not in s:
        skipped.append(rel + '（沒有 </head>）')
        continue
    s = s.replace('</head>', tag + '</head>', 1)
    open(path, 'w', encoding='utf-8').write(s)
    added.append(rel)

print('已加入 %d 頁' % len(added))
for x in added:
    print('  +', x)
if skipped:
    print('略過：', ', '.join(skipped))
