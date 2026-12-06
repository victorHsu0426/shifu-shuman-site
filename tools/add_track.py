# -*- coding: utf-8 -*-
"""把 js/track.js 注入所有頁面（可重複執行）。"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    n = 0
    for f in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
        rel = os.path.relpath(f, ROOT)
        s = open(f, encoding='utf-8').read()
        if 'js/track.js' in s:
            continue
        if '</head>' not in s:
            continue
        if os.path.basename(rel) == '404.html' and os.sep not in rel:
            src = '/js/track.js'
        else:
            src = '../' * rel.count(os.sep) + 'js/track.js'
        tag = '<script src="%s" defer></script>\n' % src
        m = re.search(r'<script src="[^"]*js/site\.js" defer></script>\n?', s)
        if m:
            s = s[:m.end()] + tag + s[m.end():]
        else:
            s = s.replace('</head>', tag + '</head>', 1)
        open(f, 'w', encoding='utf-8').write(s)
        n += 1
    print('注入 track.js：%d 頁' % n)


if __name__ == '__main__':
    main()
